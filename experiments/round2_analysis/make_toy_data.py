#!/usr/bin/env python3
"""Create a small synthetic DATA_ROOT with the layout analyze.py expects.

Use it only to check that analyze.py runs in your environment:
  python make_toy_data.py toy && python analyze.py toy --ours kd --out toy_results
The numbers it produces are meaningless.
"""
import csv
import os
import sys

import numpy as np

root = sys.argv[1] if len(sys.argv) > 1 else "toy"
rng = np.random.default_rng(0)
n_id, d = 80, 64
counts = {"train": 20, "val": 3, "test": 6}
centres = rng.normal(size=(n_id, d))
noise = {"raw16": 3.0, "direct_lr": 1.4, "finetune": 1.5, "kd": 1.3}

os.makedirs(root, exist_ok=True)
countries, genders = ["China", "Japan", "Korea", "Thailand"], ["male", "female"]
with open(os.path.join(root, "groups.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["identity", "country", "gender"])
    for i in range(n_id):
        g = i // 10
        w.writerow([i, countries[g // 2], genders[g % 2]])

labels = {s: np.repeat(np.arange(n_id), n) for s, n in counts.items()}
os.makedirs(os.path.join(root, "pixels"), exist_ok=True)
for s in ("train", "val", "test"):
    px = rng.integers(0, 255, size=(len(labels[s]), 16, 16, 3), dtype=np.uint8)
    np.save(os.path.join(root, "pixels", f"{s}_lr16.npy"), px)

for pi, (p, sigma) in enumerate(noise.items()):
    for seed in range(3):
        out = os.path.join(root, p, f"seed{seed}")
        os.makedirs(out, exist_ok=True)
        r = np.random.default_rng(100 * seed + pi)
        for s, lab in labels.items():
            emb = centres[lab] + sigma * r.normal(size=(len(lab), d))
            np.save(os.path.join(out, f"{s}_emb.npy"), emb.astype(np.float32))
            np.save(os.path.join(out, f"{s}_lab.npy"), lab)
print("toy data written to", root)
