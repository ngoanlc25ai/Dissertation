# Experiment notebook (Kaggle)

`face16_round3.ipynb` is the notebook that produced every number in the paper (EXP `eval10_img112_seed42_m0_lrresize`), extended for the reviewer's round-2 requests.

The copy in this public repository has **all outputs removed**: they contained face images and the names of the evaluation identities. The Google Drive link to the dataset is also removed. To run it, set `GDRIVE_ZIP` in the CONFIG cell or attach the dataset as a Kaggle input.

## Default settings reproduce the paper

With the default CONFIG the notebook trains and evaluates exactly as in the original run:

- same identity split (`SPLIT_SEED = 42`)
- same training seed (`TRAIN_SEED = 42`)
- same output folder names, so finished checkpoints from earlier sessions are reused

This was checked on synthetic data, where the original and the round-3 notebook produced bit-identical embeddings and accuracies.

## What the round-3 version adds

| Addition | Reviewer comment |
|---|---|
| `SPLIT_SEED` / `TRAIN_SEED`: varying `TRAIN_SEED` (43, 44) keeps the same 80 identities and the same 3,287 test images, so runs can be compared pair by pair (McNemar). | N2.1 |
| `eval_pixels16.npy`: 16×16 pixels of the evaluation images, used by the near-duplicate analysis. | N2.5, N5 |
| `RUN_PLAN['kd_rand']`: distillation from random initialisation (20 epochs). | N4 |
| `RUN_PLAN['direct42']`: direct LR training for 42 epochs (compute-matched). | N4 |
| `RUN_PLAN['kd_beta']`: distillation with other weights β, e.g. `[0.5, 1, 2]` (the paper uses β = 4). | N4, question 3 |

## Suggested Kaggle sessions

1. **Defaults, `Save & Run All`.** The existing models are reloaded from the previous output (add it with *Add Input*). Only `eval_pixels16.npy` is new. Run time is a few minutes.
2. **`TRAIN_SEED = 43`.** Trains a new teacher, direct LR, fine-tuning and distillation model. This takes several hours; if the session runs out of time, the notebook resumes from its last checkpoint.
3. **`TRAIN_SEED = 44`.** Same as 2.
4. **Back to `TRAIN_SEED = 42`, with the controls switched on in `RUN_PLAN`.**

## Analysing the results

Download each `results_<EXP>.zip`, unzip it, then run:

```bash
python experiments/round2_analysis/from_kaggle.py --out DATA_ROOT \
    seed42=results_eval10_img112_seed42_m0_lrresize \
    seed43=results_eval10_img112_seed42_m0_lrresize_tseed43 \
    seed44=results_eval10_img112_seed42_m0_lrresize_tseed44
python experiments/round2_analysis/analyze.py DATA_ROOT --ours kd --out results/
```

`analyze.py` uses the notebook's classifier and near-duplicate protocols. On a single seed it reproduces the notebook's own accuracy table; this was checked on synthetic data, where all 11 values matched.
