#!/usr/bin/env python3
"""Round 2 analysis for the 16x16 cross-resolution face recognition study.

Computes, from saved embeddings, every number requested in
PhD_Dissertation/Review/Review_Report_Round2.md that does not need new training:

  N2.1  mean +/- std over seeds, and exact McNemar tests between pipelines
  N3    one classifier-tuning protocol applied identically to every pipeline
  N5    near-duplicate statistics, cross-identity near-duplicates, and
        accuracy with near-duplicate test images removed
  N6    nearest-centroid vs. linear-probe accuracy side by side
  M5.4  exact per-identity median / quartiles / min / max
  M5.5  per-group accuracy with bootstrap confidence intervals over identities

Expected input layout (one folder per pipeline and seed):

  DATA_ROOT/
    groups.csv                      identity,country,gender  (80 evaluation identities)
    pixels/                         optional, for the near-duplicate analysis (N5)
      train_lr16.npy, val_lr16.npy  (N, 16, 16, 3) uint8, same order as the embeddings
      test_lr16.npy                 (N_test, 16, 16, 3)
    <pipeline>/seed<k>/
      train_emb.npy  val_emb.npy  test_emb.npy        (N, d) float, flip-TTA already applied
      train_lab.npy  val_lab.npy  test_lab.npy        (N,) int identity labels (0..79)

Pipelines are the folder names, e.g. raw16, hr_direct16, direct_lr, finetune, kd,
hr_teacher128, kd_beta0, kd_randinit, direct_lr_42ep.
Within one seed, all pipelines must use the same image order in each split
(required for the paired McNemar test).

The classifier and near-duplicate protocols reproduce the Kaggle notebook
(cells 8 and 8b), so a single-seed run reproduces the numbers in Table 3.
Use from_kaggle.py to convert the notebook's results folder into this layout.

Usage:
  python analyze.py DATA_ROOT --ours kd --out results/
"""
import argparse
import csv
import json
import os
from collections import defaultdict

import numpy as np
from scipy.stats import binom
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, normalize

C_GRID = [0.01, 0.1, 1.0, 10.0]  # same grid as the Kaggle notebook, used for every pipeline (N3)


# ----------------------------------------------------------------------------- classifiers
def centroid_predict(tr_x, tr_y, te_x):
    """Centroids from the fit images (train + val), cosine similarity, as in the notebook."""
    tr_x, te_x = normalize(tr_x), normalize(te_x)
    classes = np.unique(tr_y)
    cents = normalize(np.stack([tr_x[tr_y == c].mean(0) for c in classes]))
    return classes[np.argmax(te_x @ cents.T, axis=1)]


def linear_probe_predict(tr_x, tr_y, va_x, va_y, te_x, seed, standardize=False, fit_order=None):
    """Notebook protocol: choose C on val, then refit on train + val and predict test.
    Embeddings are used as given (the notebook already L2-normalises them after flip TTA);
    raw-pixel PCA features are standardised with statistics from the train split."""
    if standardize:
        sc = StandardScaler().fit(tr_x)
        tr_x, va_x, te_x = sc.transform(tr_x), sc.transform(va_x), sc.transform(te_x)
    best_c, best_acc = None, -1.0
    for c in C_GRID:
        clf = LogisticRegression(C=c, max_iter=3000)
        clf.fit(tr_x, tr_y)
        acc = (clf.predict(va_x) == va_y).mean()
        if acc > best_acc:
            best_c, best_acc = c, acc
    fx, fy = np.vstack([tr_x, va_x]), np.concatenate([tr_y, va_y])
    if fit_order is not None:                      # refit in the notebook's original image order
        fx, fy = fx[fit_order], fy[fit_order]
    clf = LogisticRegression(C=best_c, max_iter=3000).fit(fx, fy)
    return clf.predict(te_x), best_c


# ----------------------------------------------------------------------------- statistics
def mcnemar_exact(correct_a, correct_b):
    """Two-sided exact McNemar test on paired correctness vectors."""
    b = int(np.sum(correct_a & ~correct_b))  # A right, B wrong
    c = int(np.sum(~correct_a & correct_b))  # A wrong, B right
    n = b + c
    p = 1.0 if n == 0 else min(1.0, 2.0 * binom.cdf(min(b, c), n, 0.5))
    return b, c, p


def per_identity_acc(correct, labels):
    ids = np.unique(labels)
    return ids, np.array([correct[labels == i].mean() for i in ids])


def bootstrap_group_ci(id_acc_by_id, ids, n_boot=10000, seed=0):
    rng = np.random.default_rng(seed)
    vals = np.array([id_acc_by_id[i] for i in ids])
    boots = rng.choice(vals, size=(n_boot, len(vals)), replace=True).mean(1)
    return vals.mean(), np.percentile(boots, 2.5), np.percentile(boots, 97.5)


def near_duplicates(train_px, test_px, train_lab, test_lab, thr=0.99, chunk=2048):
    """Notebook protocol: mean-centred pixel vectors, cosine similarity, nearest neighbour of each
    test image among the fit images (train + val). A test image is a near-duplicate if that
    similarity exceeds thr; it is a cross-identity case if the neighbour has another identity."""
    def prep(px):
        f = px.reshape(len(px), -1).astype(np.float32)
        f -= f.mean(1, keepdims=True)
        return f / (np.linalg.norm(f, axis=1, keepdims=True) + 1e-8)
    tr, te = prep(train_px), prep(test_px)
    best = np.empty(len(te), np.float32); nn_ = np.empty(len(te), int)
    for s in range(0, len(te), chunk):
        sims = te[s:s + chunk] @ tr.T
        best[s:s + chunk], nn_[s:s + chunk] = sims.max(1), sims.argmax(1)
    same = train_lab[nn_] == test_lab
    is_dup = best > thr
    cross_pairs = [(int(i), int(nn_[i]), int(test_lab[i]), int(train_lab[nn_[i]]), float(best[i]))
                   for i in np.flatnonzero(is_dup & ~same)]
    return is_dup, is_dup & same, cross_pairs, float(same.mean())


# ----------------------------------------------------------------------------- main
def load_split(folder, split):
    return np.load(os.path.join(folder, f"{split}_emb.npy")), np.load(os.path.join(folder, f"{split}_lab.npy"))


def fit_order(folder):
    """Order of train+val rows in the original notebook (written by from_kaggle.py), if available."""
    a, b = (os.path.join(folder, f"{s}_row.npy") for s in ("train", "val"))
    if os.path.exists(a) and os.path.exists(b):
        return np.argsort(np.concatenate([np.load(a), np.load(b)]), kind="stable")
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--ours", default="kd")
    ap.add_argument("--out", default="results")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    pipelines = sorted(d for d in os.listdir(args.root)
                       if os.path.isdir(os.path.join(args.root, d)) and d != "pixels")
    groups = {}
    gpath = os.path.join(args.root, "groups.csv")
    if os.path.exists(gpath):
        with open(gpath) as f:
            for r in csv.DictReader(f):
                groups[int(r["identity"])] = f'{r["country"]} {r["gender"]}'

    # near-duplicates (seed-independent; uses the test order of the first seed folder)
    dup_mask, dup_report = None, None
    px = os.path.join(args.root, "pixels")
    if os.path.exists(os.path.join(px, "test_lr16.npy")):
        first = os.path.join(args.root, pipelines[0], sorted(os.listdir(os.path.join(args.root, pipelines[0])))[0])
        _, trl = load_split(first, "train")
        _, val = load_split(first, "val")
        _, tel = load_split(first, "test")
        fit_px = np.concatenate([np.load(os.path.join(px, "train_lr16.npy")), np.load(os.path.join(px, "val_lr16.npy"))])
        dup_mask, same_mask, cross, nn_acc = near_duplicates(fit_px, np.load(os.path.join(px, "test_lr16.npy")),
                                                             np.concatenate([trl, val]), tel)
        dup_report = {"n_test": int(len(tel)),
                      "near_dup_frac": float(dup_mask.mean()),
                      "same_identity_dup_frac": float(same_mask.mean()),
                      "pixel_1nn_accuracy": nn_acc,
                      "cross_identity_pairs": cross}
        with open(os.path.join(args.out, "near_duplicates.json"), "w") as f:
            json.dump(dup_report, f, indent=1)

    res = defaultdict(lambda: defaultdict(list))   # res[pipeline][metric] -> list over seeds
    correct = defaultdict(dict)                    # correct[pipeline][seed] -> bool vector (LP)
    labels_by_seed = {}
    id_stats = {}
    group_acc = defaultdict(dict)

    for p in pipelines:
        for sd in sorted(os.listdir(os.path.join(args.root, p))):
            folder = os.path.join(args.root, p, sd)
            seed = int(sd.replace("seed", ""))
            trx, try_ = load_split(folder, "train")
            vax, vay = load_split(folder, "val")
            tex, tey = load_split(folder, "test")
            labels_by_seed[seed] = tey
            cen = centroid_predict(np.vstack([trx, vax]), np.concatenate([try_, vay]), tex)
            lp, c = linear_probe_predict(trx, try_, vax, vay, tex, seed, standardize=p.startswith("raw"),
                                         fit_order=fit_order(folder))
            ok = lp == tey
            correct[p][seed] = ok
            res[p]["centroid"].append(100 * (cen == tey).mean())
            res[p]["linear_probe"].append(100 * ok.mean())
            res[p]["chosen_C"].append(c)
            if dup_mask is not None:
                res[p]["linear_probe_no_dup"].append(100 * ok[~dup_mask].mean())
                res[p]["centroid_no_dup"].append(100 * (cen == tey)[~dup_mask].mean())
            ids, accs = per_identity_acc(ok, tey)
            id_stats.setdefault(p, []).append(accs)
            if groups:
                by_id = dict(zip(ids, accs))
                for g in sorted(set(groups.values())):
                    gids = [i for i in ids if groups.get(int(i)) == g]
                    group_acc[p].setdefault(g, []).append(bootstrap_group_ci(by_id, gids, seed=seed))

    # ---- summary table (N2.1, N5, N6)
    lines = ["| Pipeline | Seeds | Centroid (%) | Linear probe (%) | LP w/o near-dups (%) | C chosen |",
             "|---|---|---|---|---|---|"]
    def ms(v):
        v = np.asarray(v, float)
        return f"{v.mean():.1f} ± {v.std(ddof=1):.1f}" if len(v) > 1 else f"{v.mean():.1f}"
    for p in pipelines:
        r = res[p]
        lines.append(f"| {p} | {len(r['linear_probe'])} | {ms(r['centroid'])} | {ms(r['linear_probe'])} | "
                     f"{ms(r['linear_probe_no_dup']) if r['linear_probe_no_dup'] else '–'} | {r['chosen_C']} |")

    # ---- McNemar (N2.1): ours vs every other pipeline, per seed
    lines += ["", f"McNemar (exact, two-sided), linear probe, `{args.ours}` vs. baseline:", "",
              "| Baseline | Seed | ours right / base wrong | ours wrong / base right | p |", "|---|---|---|---|---|"]
    for p in pipelines:
        if p == args.ours:
            continue
        for seed in sorted(correct[args.ours]):
            if seed in correct[p] and len(correct[p][seed]) == len(correct[args.ours][seed]):
                b, c, pv = mcnemar_exact(correct[args.ours][seed], correct[p][seed])
                lines.append(f"| {p} | {seed} | {b} | {c} | {pv:.4f} |")

    # ---- per-identity statistics (M5.4)
    lines += ["", "Per-identity linear-probe accuracy (pooled over seeds):", "",
              "| Pipeline | Median | Q1 | Q3 | Min | Max |", "|---|---|---|---|---|---|"]
    for p in pipelines:
        a = 100 * np.mean(np.stack(id_stats[p]), axis=0)  # mean over seeds per identity
        q1, med, q3 = np.percentile(a, [25, 50, 75])
        lines.append(f"| {p} | {med:.1f} | {q1:.1f} | {q3:.1f} | {a.min():.1f} | {a.max():.1f} |")

    # ---- groups with bootstrap CI (M5.5)
    if groups:
        lines += ["", "Per-group linear-probe accuracy, mean [95% bootstrap CI over identities], first seed:", ""]
        gnames = sorted(set(groups.values()))
        lines.append("| Pipeline | " + " | ".join(gnames) + " |")
        lines.append("|---|" + "---|" * len(gnames))
        for p in pipelines:
            cells = [f"{100*m:.1f} [{100*lo:.1f}, {100*hi:.1f}]" for (m, lo, hi) in
                     (group_acc[p][g][0] for g in gnames)]
            lines.append(f"| {p} | " + " | ".join(cells) + " |")

    if dup_report:
        lines += ["", f"Near-duplicates (pixel cosine > 0.99): {100*dup_report['near_dup_frac']:.2f}% of test images; "
                      f"same identity: {100*dup_report['same_identity_dup_frac']:.2f}%; "
                      f"cross-identity pairs to inspect: {len(dup_report['cross_identity_pairs'])} "
                      f"(listed in near_duplicates.json)."]

    report = "\n".join(lines)
    with open(os.path.join(args.out, "summary.md"), "w") as f:
        f.write(report + "\n")
    print(report)


if __name__ == "__main__":
    main()
