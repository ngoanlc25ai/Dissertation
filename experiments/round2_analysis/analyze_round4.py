#!/usr/bin/env python3
"""Round-4 analysis (reviewer report round 3): extends analyze.py without changing it.

Changes and additions, all computed from saved embeddings:
  R4.1  linear-probe C grid extended to {0.01, 0.1, 1, 10, 100, 1000}
  M4    the four images of the two cross-identity duplicate photographs are removed
        (--exclude-img; ids refer to the `img` column of the notebook's eval_split.csv)
  R4.2  cluster statistics (intra/inter-identity cosine, separation d'), nearest centroid
        on whitened embeddings, and 1:1 verification on the test split (ROC AUC, TAR@FAR)
  R2.3  validation accuracy for model choice, and per-pipeline predictions for Holm-corrected
        McNemar tests (done by the caller from predictions.npz)

Usage:
  python analyze_round4.py DATA_ROOT EVAL_SPLIT_CSV --out OUT --exclude-img 62200 65731 65633 62268
DATA_ROOT is the layout written by from_kaggle.py (one seed folder per pipeline).
"""
import argparse
import json
import os

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, normalize

C_GRID = [0.01, 0.1, 1.0, 10.0, 100.0, 1000.0]


def probe(trx, try_, vax, vay, tex, standardize, fit_order):
    if standardize:
        sc = StandardScaler().fit(trx)
        trx, vax, tex = sc.transform(trx), sc.transform(vax), sc.transform(tex)
    val_acc = {}
    for c in C_GRID:
        val_acc[c] = (LogisticRegression(C=c, max_iter=5000).fit(trx, try_).predict(vax) == vay).mean()
    best = max(C_GRID, key=lambda c: (val_acc[c], -c))          # ties -> smaller C
    fx, fy = np.vstack([trx, vax]), np.concatenate([try_, vay])
    if fit_order is not None:
        fx, fy = fx[fit_order], fy[fit_order]
    pred = LogisticRegression(C=best, max_iter=5000).fit(fx, fy).predict(tex)
    return pred, best, val_acc


def centroid(trx, try_, tex, whiten=False):
    if whiten:                                   # ZCA whitening fitted on the fit images, small ridge
        mu = trx.mean(0); cov = np.cov(trx - mu, rowvar=False)
        w, v = np.linalg.eigh(cov + 1e-3 * np.trace(cov) / len(cov) * np.eye(len(cov)))
        W = v @ np.diag(w ** -0.5) @ v.T
        trx, tex = (trx - mu) @ W, (tex - mu) @ W
    trx, tex = normalize(trx), normalize(tex)
    cls = np.unique(try_)
    cents = normalize(np.stack([trx[try_ == k].mean(0) for k in cls]))
    return cls[np.argmax(tex @ cents.T, 1)]


def pair_scores(x, y):
    x = normalize(x); s = x @ x.T
    iu = np.triu_indices(len(x), 1)
    same = (y[:, None] == y[None, :])[iu]
    return s[iu], same


def verification(scores, same):
    gen, imp = scores[same], np.sort(scores[~same])
    out = {}
    for far in (1e-2, 1e-3):
        thr = imp[int(np.ceil((1 - far) * len(imp))) - 1]
        out[f"TAR@FAR={far:g}"] = float((gen > thr).mean())
    # ROC AUC by rank statistic
    allv = np.concatenate([gen, imp]); r = allv.argsort().argsort() + 1
    out["AUC"] = float((r[:len(gen)].sum() - len(gen) * (len(gen) + 1) / 2) / (len(gen) * len(imp)))
    mi, mo, vi, vo = gen.mean(), imp.mean(), gen.var(), imp.var()
    out.update(intra_cos=float(mi), inter_cos=float(mo), dprime=float((mi - mo) / np.sqrt((vi + vo) / 2)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("eval_split")
    ap.add_argument("--out", required=True)
    ap.add_argument("--exclude-img", nargs="*", type=int, default=[])
    ap.add_argument("--pipelines", nargs="*")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    es = pd.read_csv(args.eval_split)
    excl_rows = set(np.flatnonzero(es.img.isin(args.exclude_img).values).tolist())
    pipes = args.pipelines or sorted(d for d in os.listdir(args.root) if os.path.isdir(os.path.join(args.root, d)) and d != "pixels")
    px = {s: np.load(os.path.join(args.root, "pixels", f"{s}_lr16.npy")) for s in ("train", "val", "test")}
    rows, preds = [], {}
    for p in pipes:
        sd = sorted(os.listdir(os.path.join(args.root, p)))[0]
        f = os.path.join(args.root, p, sd)
        L = {s: (np.load(f"{f}/{s}_emb.npy"), np.load(f"{f}/{s}_lab.npy"), np.load(f"{f}/{s}_row.npy")) for s in ("train", "val", "test")}
        keep = {s: ~np.isin(L[s][2], list(excl_rows)) for s in L}
        trx, try_, trr = (a[keep["train"]] for a in L["train"])
        vax, vay, var_ = (a[keep["val"]] for a in L["val"])
        tex, tey, ter = (a[keep["test"]] for a in L["test"])
        order = np.argsort(np.concatenate([trr, var_]), kind="stable")
        pred, c, va = probe(trx, try_, vax, vay, tex, p.startswith("raw"), order)
        r = dict(pipeline=p, n_test=len(tey), probe=100 * (pred == tey).mean(), C=c,
                 val_probe=100 * max(va.values()), val_probe_C=max(va, key=va.get),
                 val_probe_C10=100 * va[10.0])
        preds[f"probe_{p}"] = pred == tey
        if not p.startswith("raw"):
            fx, fy = np.vstack([trx, vax]), np.concatenate([try_, vay])
            cen = centroid(fx, fy, tex) == tey; wcen = centroid(fx, fy, tex, whiten=True) == tey
            preds[f"cent_{p}"] = cen
            r.update(centroid=100 * cen.mean(), centroid_white=100 * wcen.mean())
            r.update(verification(*pair_scores(tex, tey)))
        rows.append(r); print(r, flush=True)
        if p == pipes[0]:
            np.save(os.path.join(args.out, "test_labels.npy"), tey); np.save(os.path.join(args.out, "test_rows.npy"), ter)
    # near-duplicate mask on the kept test images (notebook protocol, threshold 0.99)
    first = os.path.join(args.root, pipes[0], sorted(os.listdir(os.path.join(args.root, pipes[0])))[0])
    rr = {s: np.load(f"{first}/{s}_row.npy") for s in ("train", "val", "test")}
    lab = {s: np.load(f"{first}/{s}_lab.npy") for s in ("train", "val", "test")}
    k = {s: ~np.isin(rr[s], list(excl_rows)) for s in rr}
    def prep(a):
        a = a.reshape(len(a), -1).astype(np.float32); a -= a.mean(1, keepdims=True)
        return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-8)
    fit = prep(np.concatenate([px["train"][k["train"]], px["val"][k["val"]]])); te = prep(px["test"][k["test"]])
    flab = np.concatenate([lab["train"][k["train"]], lab["val"][k["val"]]]); tlab = lab["test"][k["test"]]
    best = np.concatenate([(te[s:s + 1024] @ fit.T).max(1) for s in range(0, len(te), 1024)])
    nn = np.concatenate([(te[s:s + 1024] @ fit.T).argmax(1) for s in range(0, len(te), 1024)])
    dup = best > 0.99
    preds["near_dup"] = dup
    for r in rows:
        r["probe_nodup"] = 100 * preds[f"probe_{r['pipeline']}"][~dup].mean()
        if f"cent_{r['pipeline']}" in preds:
            r["centroid_nodup"] = 100 * preds[f"cent_{r['pipeline']}"][~dup].mean()
    np.savez(os.path.join(args.out, "predictions.npz"), **preds)
    pd.DataFrame(rows).to_csv(os.path.join(args.out, "results.csv"), index=False)
    json.dump(dict(n_dup=int(dup.sum()), dup_frac=float(dup.mean()), cross_identity=int((dup & (flab[nn] != tlab)).sum()),
                   excluded_rows=sorted(int(x) for x in excl_rows)), open(os.path.join(args.out, "near_dup.json"), "w"), indent=1)
    print("written", args.out)


if __name__ == "__main__":
    main()
