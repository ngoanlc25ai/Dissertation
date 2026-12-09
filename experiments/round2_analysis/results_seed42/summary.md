| Pipeline | Seeds | Centroid (%) | Linear probe (%) | LP w/o near-dups (%) | C chosen |
|---|---|---|---|---|---|
| direct_lr | 1 | 56.5 | 64.4 | 63.6 | [10.0] |
| finetune | 1 | 56.7 | 64.5 | 63.8 | [10.0] |
| hr_direct16 | 1 | 26.1 | 44.9 | 44.1 | [10.0] |
| hr_teacher128 | 1 | 73.9 | 80.6 | 80.0 | [10.0] |
| kd | 1 | 56.6 | 67.3 | 66.8 | [10.0] |
| raw16 | 1 | 14.4 | 31.8 | 31.0 | [0.1] |

McNemar (exact, two-sided), linear probe, `kd` vs. baseline:

| Baseline | Seed | ours right / base wrong | ours wrong / base right | p |
|---|---|---|---|---|
| direct_lr | 42 | 392 | 297 | 0.0003 |
| finetune | 42 | 264 | 171 | 0.0000 |
| hr_direct16 | 42 | 924 | 187 | 0.0000 |
| hr_teacher128 | 42 | 133 | 569 | 0.0000 |
| raw16 | 42 | 1307 | 141 | 0.0000 |

Per-identity linear-probe accuracy (pooled over seeds):

| Pipeline | Median | Q1 | Q3 | Min | Max |
|---|---|---|---|---|---|
| direct_lr | 62.5 | 53.7 | 75.9 | 22.0 | 93.8 |
| finetune | 65.4 | 54.8 | 74.4 | 24.4 | 95.8 |
| hr_direct16 | 43.0 | 31.9 | 56.2 | 4.9 | 91.2 |
| hr_teacher128 | 80.9 | 74.1 | 87.9 | 45.0 | 100.0 |
| kd | 66.3 | 58.8 | 78.4 | 19.5 | 95.8 |
| raw16 | 27.5 | 19.5 | 41.6 | 2.5 | 67.6 |

Per-group linear-probe accuracy, mean [95% bootstrap CI over identities], first seed:

| Pipeline | China female | China male | Japan female | Japan male | Korea female | Korea male | Thailand female | Thailand male |
|---|---|---|---|---|---|---|---|---|
| direct_lr | 53.8 [46.7, 59.8] | 65.2 [57.0, 73.6] | 63.2 [52.7, 73.7] | 55.8 [51.3, 60.4] | 81.4 [75.7, 86.9] | 66.7 [52.8, 79.5] | 60.2 [53.9, 67.0] | 64.3 [54.6, 72.9] |
| finetune | 59.9 [52.6, 65.5] | 66.0 [59.9, 71.8] | 60.8 [50.1, 71.8] | 57.6 [51.0, 64.5] | 78.8 [74.8, 82.8] | 67.1 [53.0, 80.3] | 58.3 [51.4, 65.1] | 63.4 [54.6, 71.6] |
| hr_direct16 | 39.7 [32.9, 45.8] | 45.8 [35.4, 56.6] | 44.5 [31.8, 57.8] | 36.0 [28.8, 44.5] | 63.7 [57.0, 70.4] | 45.2 [29.5, 61.2] | 40.9 [34.3, 47.7] | 36.2 [28.8, 43.9] |
| hr_teacher128 | 73.7 [65.8, 80.1] | 79.5 [74.3, 84.8] | 77.3 [70.6, 84.2] | 78.9 [74.6, 83.0] | 90.9 [88.2, 94.1] | 79.8 [70.3, 88.5] | 79.1 [76.5, 81.9] | 82.8 [76.2, 88.8] |
| kd | 61.4 [52.0, 68.4] | 68.2 [60.4, 75.5] | 63.0 [52.4, 74.3] | 61.5 [56.4, 67.7] | 80.9 [76.2, 85.4] | 68.5 [53.4, 82.0] | 65.3 [59.1, 71.9] | 65.0 [54.9, 74.3] |
| raw16 | 24.7 [17.7, 31.8] | 31.6 [21.7, 42.1] | 33.0 [22.1, 44.6] | 23.9 [18.2, 29.6] | 50.9 [44.5, 56.6] | 30.3 [19.7, 42.1] | 25.7 [18.8, 33.7] | 28.0 [20.0, 37.4] |

Near-duplicates (pixel cosine > 0.99): 3.77% of test images; same identity: 3.71%; cross-identity pairs to inspect: 2 (listed in near_duplicates.json).
