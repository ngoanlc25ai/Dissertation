#!/usr/bin/env python3
"""Convert the results folder(s) of the Kaggle notebook into the DATA_ROOT layout of analyze.py.

The notebook writes, for each experiment, a folder
  _results/<EXP>/
      eval_split.csv                  img, identity, split, country, gender, person  (sorted by img)
      emb_<model>_test<res>.npy       (n_eval_images, 512) L2-normalised flip-TTA embeddings, same row order
      eval_pixels16.npy               (n_eval_images, 16, 16, 3) uint8   [written by the round-3 notebook only]

Usage (one folder per training seed; all must share the same identity split):
  python from_kaggle.py --out DATA_ROOT  seed0=path/to/_results/EXP_seed42  seed1=path/to/_results/EXP_seed43 ...
  python analyze.py DATA_ROOT --ours kd --out results/

A single folder (one seed) is enough to reproduce Table 3 and to fill the per-identity,
per-group and near-duplicate tables; McNemar tests and mean +/- std need >= 3 seeds.
"""
import argparse
import csv
import glob
import os
import re

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

# notebook model name (+ test resolution) -> analyze.py pipeline folder
FIXED = {
    ("teacher_r128", 128): "hr_teacher128",
    ("teacher_r128", 16): "hr_direct16",
    ("direct_r16", 16): "direct_lr",
    ("fthr_r16", 16): "finetune",
    ("kd_r16", 16): "kd",
    ("kdrand_r16", 16): "kd_randinit",
    ("direct42_r16", 16): "direct_lr_42ep",
    ("codeformer", 16): "restore_codeformer",
    ("ftsched_r16", 16): "finetune_sched20",      # R2.2: teacher init, 20 epochs at LR 0.1
    ("kdsched_r16", 16): "kd_sched20",
    # round 5: 2x2 design at 8x8 (reviewer C4)
    ("teacher_r128", 8): "hr_direct8",
    ("direct_r8", 8): "direct_lr_8",
    ("ftsched_r8", 8): "finetune_sched20_8",
    ("kdrand_r8", 8): "kd_randinit_8",
    ("kdsched_r8", 8): "kd_sched20_8",
}
COUNTRY = {"Chinese": "China", "Japan": "Japan", "Korea": "Korea", "Thailand": "Thailand"}
GENDER = {"boys": "male", "girls": "female"}


def pipeline_name(model, res):
    if (model, res) in FIXED:
        return FIXED[(model, res)]
    m = re.fullmatch(r"kdb([0-9p.]+)_r16", model)          # beta sweep, e.g. kdb0p5_r16 -> kd_beta0.5
    if m and res == 16:
        return "kd_beta" + m.group(1).replace("p", ".")
    return f"{model}_test{res}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("runs", nargs="+", help="seedK=PATH_TO_RESULTS_DIR")
    args = ap.parse_args()

    ref_split = None
    for item in args.runs:
        seed_name, path = item.split("=", 1)
        split = pd.read_csv(os.path.join(path, "eval_split.csv"))
        if ref_split is None:
            ref_split = split
            ids = sorted(split.identity.unique())
            lab_of = {k: i for i, k in enumerate(ids)}
            os.makedirs(args.out, exist_ok=True)
            g = split.drop_duplicates("identity")
            with open(os.path.join(args.out, "groups.csv"), "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["identity", "country", "gender"])
                for _, r in g.iterrows():
                    w.writerow([lab_of[r.identity], COUNTRY.get(r.country, r.country), GENDER.get(r.gender, r.gender)])
            with open(os.path.join(args.out, "identity_labels.csv"), "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["label", "identity"])
                for k, i in lab_of.items():
                    w.writerow([i, k])
        elif not (split[["img", "identity", "split"]].values == ref_split[["img", "identity", "split"]].values).all():
            raise SystemExit(f"{path}: identity split differs from the first run; keep SPLIT_SEED fixed across seeds.")

        lab = split.identity.map(lab_of).values
        masks = {s: (split.split == s).values for s in ("train", "val", "test")}

        def save(pipe, feat):
            d = os.path.join(args.out, pipe, seed_name)
            os.makedirs(d, exist_ok=True)
            for s, m in masks.items():
                np.save(os.path.join(d, f"{s}_emb.npy"), feat[m].astype(np.float32))
                np.save(os.path.join(d, f"{s}_lab.npy"), lab[m])
                np.save(os.path.join(d, f"{s}_row.npy"), np.flatnonzero(m))   # original row order

        for fpath in sorted(glob.glob(os.path.join(path, "emb_*_test*.npy"))):
            m = re.fullmatch(r"emb_(.+)_test(\d+)\.npy", os.path.basename(fpath))
            model, res = m.group(1), int(m.group(2))
            save(pipeline_name(model, res), np.load(fpath))

        px_path = os.path.join(path, "eval_pixels16.npy")
        if os.path.exists(px_path):
            px = np.load(px_path)
            if seed_name == args.runs[0].split("=", 1)[0]:
                os.makedirs(os.path.join(args.out, "pixels"), exist_ok=True)
                for s, msk in masks.items():
                    np.save(os.path.join(args.out, "pixels", f"{s}_lr16.npy"), px[msk])
            # raw-pixel baseline exactly as in the notebook: PCA(128) fitted on the train split
            flat = px.reshape(len(px), -1).astype(np.float32) / 255
            n_comp = min(128, int(masks["train"].sum()) - 1, flat.shape[1])
            save("raw16", PCA(n_comp, random_state=42).fit(flat[masks["train"]]).transform(flat))
    print("written:", args.out)


if __name__ == "__main__":
    main()
