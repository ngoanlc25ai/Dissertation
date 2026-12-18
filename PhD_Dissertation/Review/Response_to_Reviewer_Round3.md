# Response to Reviewer 1 — Round 3

**Manuscript:** Cross-Resolution Feature Distillation for Face Recognition at 16×16 Pixels: An Identity-Disjoint Study
**Target journal:** Computer Vision and Image Understanding (CVIU), research article
**Revised source:** `PhD_Dissertation/manuscript.tex` (renamed from `elsarticle-template-num.tex`; builds with `latexmk -pdf manuscript.tex`)

> **Summary of this revision.** We added two independent training seeds (R1a), a schedule-matched 2×2 control of initialisation and distillation target (R2.2), a check for identity overlap between the backbone and evaluation sets (R3), embedding and verification analyses (R4), the restoration baseline (R5) and Holm correction over all 29 tests. Two items remain open: the second axis of R5, on which we ask for the reviewer's view below, and the institutional ethics determination (R6), which is in progress.

We thank the reviewer for a third careful report, and for recognising the changes of the last round. The reviewer is right that the three "runs" share one seed, that the new claim about initialisation was stated too strongly, and that several cheap analyses were missing. We have done the analyses and toned down the claims now, and set out below what still needs GPU time.

All new numbers are computed by `experiments/round2_analysis/analyze_round4.py` from the saved embeddings of runs 2 and 3, the two independent-seed runs and the schedule-matched controls; its outputs are in `experiments/round2_analysis/results_round4/` and `results_round4_leak/`.

---

## Major comments

### R1. Same seed, and run 1

**(a) Same seed.** We agree. Section 4.3 now states that all three runs use `TRAIN_SEED = 42`, share initialisation, batch order and augmentation, and differ only through non-deterministic GPU kernels, so their spread is a lower bound on the variation between independent seeds. Table 4's caption says the same, and that the standard deviation is over these three runs. We removed the statement that distillation is "possibly less variable than training from scratch". The only conclusion we now draw from the three runs is that distillation is better than fine-tuning; whether it beats training from scratch is explicitly left open.

**Independent seeds 43 and 44 (new).** We trained the teacher, the three adapted pipelines and the randomly initialised distillation student with `TRAIN_SEED = 43` and `44`, on the same identity split and test images (Section 4.3, Table 4).

| Linear probe (%) | Run 1 | Run 2 | Run 3 | Seed 43 | Seed 44 | Mean ± SD |
|---|---|---|---|---|---|---|
| Scratch | 64.8 | 64.3 | 67.3 | 64.6 | 65.8 | 65.3 ± 1.2 |
| Fine-tuning | 63.4 | 64.5 | 64.5 | 64.0 | 63.0 | 63.9 ± 0.7 |
| Distillation | 67.3 | 67.6 | 67.8 | 67.9 | 66.1 | 67.3 ± 0.7 |

- **Distillation vs. fine-tuning:** +3.8 and +3.0 points with the new seeds; significant after Holm adjustment in all four runs with saved predictions.
- **Distillation vs. scratch:** +3.3 points with seed 43 (p_H = 6.0×10⁻⁴) but only +0.3 with seed 44 (p_H = 1.00). It is significant in two of four runs.
- **What the paper now says:** distillation is better than fine-tuning, and never worse than training from scratch. It does *not* claim that distillation beats training from scratch (Section 5.2, abstract, conclusion).
- **Embedding and verification:** the results repeat with both seeds (d′ 1.42 and 1.40 vs. at most 1.29; AUC 0.845 and 0.842 vs. at most 0.826).
- **Overlap check (R3):** both seeds are included, with the same outcome.
- **Resumed sessions:** both seed runs ran out of host memory during the distillation student and were resumed from the epoch-9 checkpoint (Section 4.3). We traced this to pinned host memory in the batch loader, which the notebook no longer uses.

Varying `SPLIT_SEED` is noted as future work.

**(b) Run 1.** The authors confirm that run 1 used exactly the configuration of runs 2–3: margin m = 0, bicubic resizing of every input to 112×112, and the same learning rates and schedules. Section 4.3 now states this. The run-to-run differences of up to 10–18 points in backbone-validation accuracy that the reviewer noted therefore come from GPU non-determinism alone.

### R2. "Target, not initialisation"

We agree on all three points and have rewritten the claim everywhere:
- **Abstract:** now reports all three runs of the random-init student: it "was the best 16×16 model in all three runs in which it was trained (68.3–69.7%), significantly above the scratch model in all three and above the teacher-initialised student in one".
- **Highlight 5** no longer mentions it; it now reports the verification result (R4.2).
- **Section 5.3**, finding 1, is now "Distillation helps even without the teacher initialisation", names the schedule confound (20 epochs at learning rate 0.1 vs. 12 epochs at 0.01) and says the result "does not yet show that the teacher initialisation is unhelpful".
- **Section 6.2** is rewritten around the schedule-matched 2×2 design (below). The random-init student is the best 16×16 model in all three runs in which it was trained and beats the scratch model in all three (+2.4, +3.7 and +3.0 points, all significant after adjustment).
- **Conclusion** says the same and asks for the schedule-matched control.

**Multiple comparisons (R2.3).** We now report Holm-adjusted p-values for all 29 McNemar tests in the paper: 15 from runs 2 and 3, five per independent seed and four for the schedule-matched controls (Tables 4 and 5; full list in `results_round4/mcnemar_holm_29.csv`). We treat adjusted p > 0.05 as not established. After adjustment, distillation vs. fine-tuning is significant in all four runs (2.2×10⁻⁵, 1.1×10⁻⁵, 3.7×10⁻⁸, 6.7×10⁻⁵). The 12-epoch distillation student vs. training from scratch is significant in run 2 and with seed 43 (7.5×10⁻⁴ each) but not in run 3 or with seed 44 (1.00 each). At a matched schedule, distillation beats scratch (0.019) and teacher-initialised fine-tuning (0.028). β = 1 vs. β = 0 (1.00), β = 8 vs. β = 4 (1.00) and every comparison of initialisation alone (1.00) are not significant.

**Schedule-matched control (R2.2, new).** We trained teacher-initialised fine-tuning and distillation with the scratch schedule (20 epochs, learning rate 0.1), from the saved run-3 teacher. With the scratch model and the random-init student, they form a 2×2 design (initialisation × target) at one schedule (Section 5.3, Table 5):

| Linear probe (%), run 3 | No distillation | Distillation |
|---|---|---|
| Random initialisation | 67.3 | 69.7 |
| Teacher initialisation | 67.4 | 69.7 |

- **Initialisation has no effect:** +0.1 points without distillation, 0.0 with it (Holm-adjusted p = 1.00 for both).
- **The distillation target adds 2.3–2.4 points:** p = 0.019 from random initialisation, 0.028 from the teacher.
- **Fine-tuning's deficit was a schedule artefact:** it reaches 64.5% with 12 epochs at 0.01 but 67.4% with the scratch schedule. The 12-epoch distillation student also gains 1.9 points with the longer schedule (p = 0.065).
- **What changes in the paper:**
  - Section 5.3 adds two findings: "the gain comes from the distillation target, not from the teacher initialisation" and "the deficit of fine-tuning comes from its schedule".
  - Section 6.2 is rewritten around them.
  - The abstract, highlights and conclusion now say that the teacher helps through its HR embedding as a target, not through its weights.
  - Limitation (vii) notes that the two schedule-matched teacher-initialised students were trained once.

### R3. Identity-disjointness across the backbone and evaluation sets

We thank the reviewer for this request: the check found a real problem. Results are in the new paragraph "Overlap between the evaluation and backbone identities" (Section 5.7), the Data split and `experiments/round2_analysis/results_round4_leak/`.

- **(i) Image level.** Every one of the 16,418 evaluation images was compared with every one of the 124,534 backbone images (mean-centred 16×16 pixel cosine). For 231 evaluation images (1.4%) the nearest backbone image exceeds 0.99 (227 exceed 0.999). They belong to five evaluation identities.
- **(ii) Identity level.** For each evaluation identity, the HR-teacher centroid was compared with every backbone identity's. 11 pairs (10 evaluation identities) are more similar than the evaluation identity's most similar other evaluation identity.
- **Two evaluation identities are backbone identities under another name.** One is filed under a romanised stage name in the evaluation set and under the Sino-Vietnamese reading of the same name in the backbone set (centroid cosine 0.90; 159 of 239 images above 0.99). The other has given and family names in reverse order (0.80). In addition, 54 photographs are filed under one evaluation identity and under a differently named backbone identity (photographs of both people, or labelling errors). The other nine flagged pairs have different names; they were not inspected visually (some may be relatives or look-alikes), and the paper says so.
- **Effect.** We repeated every analysis of runs 2 and 3 (including the schedule-matched controls) and of both independent-seed runs without the two identities and without every remaining evaluation image above 0.99 to a backbone image (78 identities, 3,185 test images). No linear-probe accuracy of a main pipeline changes by more than 0.6 points. Of the 29 Holm-adjusted McNemar tests, three change their verdict at 0.05. All three compare two distillation students that differ only in initialisation or schedule (run 3 random vs. teacher init 0.083 → 0.048; seed 44, 0.0063 → 0.054; 20 vs. 12 epochs 0.065 → 0.038). None of the paper's conclusions rests on them. The ranking of the main pipelines is unchanged. The Data split no longer states that no evaluation identity appears in the backbone set; it says what was found.

Within the evaluation set, the two duplicated photographs are now removed (minor 4).

### R4. Analyses from the saved embeddings

**R4.1 Probe grid.** The grid is now {0.01, 0.1, 1, 10, 100, 1000}. With the larger grid, every learned 16×16 pipeline except one still selects C = 10, which is now an interior value; the compute-matched direct model selects C = 1, and the HR teacher tested directly on 16×16 images in run 2 selects C = 100 (+1.2 points). **No ranking changes.** All tables use the new grid.

**R4.2 Embedding analysis and verification.** New Table 7 and a rewritten Section 6.1. The results contradict our earlier interpretation, and we now say so:
- **Separation d'** between same- and different-identity cosine similarities is higher for distillation (1.42 / 1.43 in runs 2 / 3) than for training from scratch (1.28 / 1.31) or fine-tuning (1.26 / 1.26).
- **Whitened nearest centroid:** whitening with enrolment statistics raises centroid accuracy by 3.4–8.3 points for the adapted pipelines. Distillation then becomes the best of the three (64.9% / 65.2%). The plain centroid result was hiding the gain because the embedding space is anisotropic.
- **1:1 verification** over all test pairs: distillation raises ROC AUC by 0.02–0.03 over both baselines in both runs (0.845 / 0.851 vs. ≤ 0.831). However, TAR at FAR = 10⁻³ stays below 10% for every 16×16 pipeline, and we report it as such.

We therefore withdraw the reading that distillation "adds linearly separable information without tightening identity clusters". The gain is modest but real, and the plain cosine centroid is too crude a measure to show it.

### R5. Breadth

**Restoration baseline (new, Section 5.4).** In the seed-43 and seed-44 runs, each 16×16 evaluation image was upsampled to 512×512, restored with CodeFormer (official code and weights, w = 0.5), downsampled to 128×128 and embedded by that run's HR teacher. Linear probe: 46.6% and 47.1%, against 46.6% and 44.9% for the HR teacher on the bicubic input (unadjusted p = 1.00 and 0.023). That is at most 2.2 points of gain, and 19–21 points below distillation. Restoration helps the plain centroid (37.4/36.5% vs. 26.8/25.3%) and the AUC (0.695 vs. 0.654/0.666), but every adapted pipeline is far ahead. Limitation (viii) now says that only one pretrained restoration model at one fidelity weight was tested.

**Additional axis (not yet in this revision).** We have not yet added one of (a)–(c), and we would value the reviewer's view before choosing.

- **(a) A public pretrained teacher.** We see it as the most natural next step after R2.2, since the teacher's target is what helps. The public face models we know of are trained on web-scale celebrity datasets (e.g. MS1MV2, WebFace). Our evaluation identities are East and Southeast Asian actors and singers, and some of them may be in those datasets. A teacher that has seen evaluation identities would break the identity-disjoint protocol, which is the core of this study. Limitation (iii) now says so.
- **(b) A second resolution.** This is what we plan to run next, at 8×8 with the run-3 teacher, using the main pipelines and the random-init student. It keeps the protocol intact and tests whether the target-versus-initialisation result holds at a harder resolution.
- **(c) TinyFace.** It uses its own open-set protocol, so we leave it for future work (limitation (i)).

We would welcome the reviewer's view on whether (b) at 8×8 would meet this request, or whether (a) is still preferred given the overlap issue.

### R6. Ethics

**In progress.** The authors, with the supervising professor, are requesting a determination from the institution's ethics committee and will state it, together with the applicable data-protection basis, in the Ethics statement.

---

## Minor comments

| # | Response |
|---|---|
| 1 | Section 6.2 now reads "significantly worse than training from scratch in run 3; in run 2 the two are equal". |
| 2 | Section 5.3, finding 3 is now "Accuracy *tends* to increase with the distillation weight". The validation split of the evaluation identities selects β = 8 (62.8, 64.1, 66.0, 65.6, 67.0% for β = 0, 1, 2, 4, 8). As requested, β is now also selected on the held-out validation images of the 609 backbone identities, which share no identity with the evaluation set: 61.5, 63.1, 62.9, 63.8, 63.2% after 12 epochs, so this rule selects β = 4 (new Fig. 5c). Every β > 0 is above fine-tuning by both rules, but they disagree on the best value, and the differences among β ≥ 1 are at most 11 of 1,218 images. The text now says that any β between 1 and 8 helps, not that one value is best. |
| 3 | Eq. 1 is now the normalised-softmax loss actually used, citing NormFace (Wang et al., ACM MM 2017) and noting that it is ArcFace with zero margin. The text no longer calls the models ArcFace-trained, and adds a sentence on why a large margin fails with 609 identities. The preliminary m = 0.3 run did use the warm-up, with the margin increased linearly from zero over the first three epochs; the text now says so. |
| 4 | Both duplicated photographs are removed in all four copies (2 test, 2 training images). Every number in the paper is recomputed without them (3,285 test images). |
| 5 | Done: both letter and manuscript now say 0.5–0.9 points, after removing the duplicates and with the extended grid. |
| 6 | Table 4's caption states that the runs share seed 42, that the SD is over these three runs, and the number of test images per run. |
| 7 | Fig. 5 is redrawn from the per-epoch logs of all nine models of run 3, exported from the checkpoints. Every control is now labelled: dashed lines show the compute-matched direct model (42 epochs) and the randomly initialised distillation student, and the new panel (c) shows the β sweep. The text gives the exact epoch-12 values instead of values read from the plot. |
| 8 | Fig. 2 (accuracy vs. resolution) is removed. |
| 9 | Fig. 1 now shows the 16×16 inputs unblurred, exactly as the models receive them, without names. The 128×128 columns stay blurred, and the caption and Ethics statement say so. |
| 10 | `cas-sc.cls` and `cas-common.sty` (LPPL) are now in the folder. The main file is renamed `manuscript.tex`, a `README.md` gives the build command, and the unused `elsarticle` templates, `.bst` files and the removed figure are in `_not_for_submission/`. |
| 11 | `\cortext[1]` now matches `\cormark[1]`. The "Corresponding author" footnote now appears on the title page; it was missing before. |
| 12 | Both arXiv identifiers verified against arxiv.org: 2605.14166 is Carraro et al., "You Only Landmark Once…" (13 May 2026); 2606.29198 is Tang et al., "DTI: Dynamic Trajectory Initialization for Generative Face Video Super-Resolution" (28 June 2026). NormFace and Holm (1979) are added. |
| 13 | The abstract and highlights are rewritten after R1 and R2 and remain within the limits. |

---

## Questions to the authors

1. *Run 1 configuration?* Same as runs 2–3 (R1b).
2. *Seeds 43 and 44?* Both are in Table 4 (R1a).
3. *Teacher-init students at 20 epochs and LR 0.1?* Done: initialisation has no effect at that schedule; the target adds 2.3–2.4 points (R2.2).
4. *Evaluation identities with a backbone match?* Two found; results unchanged without them (R3).
5. *Ranking with C > 10?* Unchanged (R4.1).
