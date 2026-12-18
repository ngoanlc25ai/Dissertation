# Round 2 experiments: what to run and how to analyse it

> **Update (round 3).** The authors' experiment notebook is now in `experiments/kaggle/`. Its results folders can be converted directly with `from_kaggle.py`, and `analyze.py` uses the notebook's own classifier and near-duplicate protocols. It reproduces the notebook's accuracy table exactly. Section 3 below is answered by the notebook and has been filled into the manuscript.

This folder lists the experiments requested by Reviewer 1 in `PhD_Dissertation/Review/Review_Report_Round2.md` and provides `analyze.py`, which turns saved embeddings into every table the revision needs.

The training code for the teacher and student is not in this repository, so the training runs must be done with the authors' own code. `analyze.py` only needs the **embeddings** that each trained backbone produces for the 80 evaluation identities.

## 1. Export the embeddings

Export embeddings for **every pipeline and every seed**. Use flip test-time augmentation, the same as in the paper.

```
DATA_ROOT/
  groups.csv                     identity,country,gender   (80 rows; identity = label 0..79)
  pixels/train_lr16.npy          (N_train,16,16,3) uint8   (optional; enables the near-duplicate analysis)
  pixels/test_lr16.npy           (N_test,16,16,3)  uint8
  <pipeline>/seed<k>/{train,val,test}_emb.npy   (N, d) float32
  <pipeline>/seed<k>/{train,val,test}_lab.npy   (N,)   int
```

Within one seed, every pipeline must list the images of each split **in the same order**. The paired McNemar test depends on this.

Then run:

```bash
pip install numpy scipy scikit-learn
python analyze.py DATA_ROOT --ours kd --out results/
```

`results/summary.md` contains all the tables below. `results/near_duplicates.json` lists the cross-identity near-duplicate pairs to inspect by eye.

To check the script first, run it on toy data: `python make_toy_data.py toy && python analyze.py toy --out toy_results`.

## 2. Experiments, by reviewer comment

| Priority | Comment | Pipeline folders to export | What `analyze.py` reports |
|---|---|---|---|
| **Minimum** | N2.1 seeds + McNemar | `direct_lr`, `finetune`, `kd`, each with **≥3 seeds** (seed0, seed1, seed2). Also `raw16`, `hr_direct16`, `hr_teacher128` (one seed is enough). | mean ± std, exact McNemar p-values |
| **Minimum** | N3 probe tuning | – | The same C grid is chosen on the validation split for every pipeline; the chosen C is reported. |
| **Minimum** | N5 near-duplicates | Add the `pixels/` folder | % near-duplicates, cross-identity pairs, Table 3 without them |
| **Minimum** | M5.4 per-identity | – | exact median, quartiles, min and max |
| **Minimum** | M5.5 groups | `groups.csv` | per-group mean with a 95% bootstrap CI over identities |
| **Minimum** | N2.4 restoration baseline | `restore_codeformer` (and/or `restore_gfpgan`): restore every 16×16 image to 128×128 with the CodeFormer/GFPGAN notebooks in this repo, embed the restored images with the **HR teacher**, and export | accuracy and McNemar vs. ours |
| Recommended | N4 controls | `kd_randinit` (random init + Eq. 3, 20 epochs), `direct_lr_42ep` (compute-matched), `kd_beta0` (= fine-tuning; sanity check), `kd_beta{0.5,1,2,5}` | sensitivity to β, initialisation vs. distillation target |
| Recommended | N7 stronger teacher | `kd_pretrained_teacher` (teacher = public ArcFace model, e.g. ResNet-50 trained on MS1MV2 or WebFace) | whether the conclusions hold with a standard teacher |
| Recommended | N2.3 public benchmark | TinyFace closed-set identification with the same backbones | external validity |
| Optional | Question 4 | the same pipelines at 8×8 and 32×32 (images already generated) | resolution trend for Fig. 2 |

## 3. Information to report in the paper (N3)

Please also send the following, so the `[AUTHOR CHECK]` items in the manuscript can be filled in:

- backbone and embedding dimension *d*; ArcFace *s* and *m*;
- exact distillation loss (cosine on final embeddings? any intermediate features?), β and how it was chosen;
- how the 16×16 input enters the network (upsampling method and size, or a modified stem);
- whether the student's ArcFace head is copied from the teacher, re-initialised or frozen;
- optimiser, learning-rate schedule, batch size, weight decay, augmentation, GPU, PyTorch version;
- face detector/aligner, de-duplication procedure and downsampling kernel;
- the 19 identities and 155 images that are in neither split;
- the explanation for the raw-pixel logistic regression giving ≈ 31.8–31.9% at both resolutions (e.g. PCA? regularisation?).

## Round 4 (reviewer report round 3)

`analyze_round4.py` recomputes every table from the saved embeddings with the probe grid extended to C ≤ 1000,
with the two duplicated photographs removed (`--exclude-img 62200 65731 65633 62268`), and adds 1:1 verification
(ROC AUC, TAR@FAR), the separation d', and a nearest-centroid classifier on whitened embeddings.
`analyze.py` is unchanged, so the round-3 numbers remain reproducible. Outputs: `results_round4/`
(`mcnemar_holm.csv` lists all McNemar tests with Holm-adjusted p-values).

**Overlap with the backbone identities (reviewer R3).** Notebook section 6b compares every evaluation image with
every backbone image and every evaluation identity's HR-teacher centroid with every backbone identity's; its output
(`round4/cross_split_*.csv`) contains identity names and is not committed. Two evaluation identities turned out to be
backbone identities under another spelling. `results_round4_leak/` repeats the analysis without them and without every
other evaluation image within pixel cosine 0.99 of a backbone image (`excluded_img_ids.txt`, which also holds the four
images above):

    python analyze_round4.py DATA_ROOT EVAL_SPLIT_CSV --out results_round4_leak/run3_C --exclude-img $(cat results_round4_leak/excluded_img_ids.txt)

`mcnemar_holm.csv` there gives the same 15 tests on the reduced set, with the earlier adjusted p-values beside them.

**Independent seed 43 (reviewer R1a).** `results_round4/run_s43/` and `results_round4_leak/run_s43_C/` hold the same
analysis for the run with `TRAIN_SEED = 43` (teacher, direct, fine-tuning, distillation, random-init distillation and
the CodeFormer restoration baseline, `restore_codeformer`). `mcnemar_holm_20.csv` adds its five tests to the earlier
fifteen and Holm-adjusts all twenty.

**Independent seed 44.** `run_s44/` and `run_s44_C/` hold the same analysis for `TRAIN_SEED = 44`.
`mcnemar_holm_25.csv` adds its five tests and Holm-adjusts all 25; this is the family used in the paper.

**Schedule-matched control (reviewer R2.2).** `run3_sched/` and `run3_sched_C/` hold `finetune_sched20` and `kd_sched20`
(teacher-initialised, 20 epochs at learning rate 0.1), trained in a later session from the run-3 teacher.
`mcnemar_holm_29.csv` adds their four tests and Holm-adjusts all 29; this is the family used in the paper.

## Round 5: main evaluation set of 67 identities (reviewer C1)

`results_round5/EXCLUSION_RULE.md` gives the exclusion rule, committed before any result on the reduced set was computed;
`excluded_img_ids_67.txt` lists the excluded images. Every run is analysed with

    python analyze_round4.py DATA_ROOT EVAL_SPLIT_CSV --out results_round5/RUN --exclude-img $(cat results_round5/excluded_img_ids_67.txt)

`mcnemar_holm_29.csv` holds the 29 tests with 95% confidence intervals of the paired differences (`lo`, `hi`, in points);
`sensitivity_80_78_67.csv` compares pipeline differences and rankings on 80, 78 and 67 identities;
`bias_check_excluded_vs_kept.csv` compares per-identity accuracy (on 80 identities) of the 11 newly excluded identities
with the 67 kept ones (Mann-Whitney).

`r8/` holds the 8x8 2x2 design (reviewer C4) on the same 67 identities; `mcnemar_holm_33.csv` adds its four tests
and Holm-adjusts all 33 (the family used in the paper; `mcnemar_holm_29.csv` is the earlier 16x16-only family).
