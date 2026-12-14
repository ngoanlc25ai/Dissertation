# Response to Reviewer 1 — Round 3

**Manuscript:** Cross-Resolution Feature Distillation for Face Recognition at 16×16 Pixels: An Identity-Disjoint Study
**Target journal:** Computer Vision and Image Understanding (CVIU), research article
**Revised source:** `PhD_Dissertation/manuscript.tex` (renamed from `elsarticle-template-num.tex`; builds with `latexmk -pdf manuscript.tex`)

> **Status of this draft (internal).** This revision does everything that needs no new training: all numbers are recomputed from the saved embeddings with the extended probe grid and without the duplicated photographs, the verification and embedding analyses are added, the multiple tests are Holm-corrected, the claims are reworded, and the build and formatting comments are addressed. Items that need new training runs (R1a, R2.2, R5) and the institutional ethics determination (R6) are still open. They are marked **[AUTHOR ACTION]** here and in red in the PDF.

We thank the reviewer for a third careful report, and for recognising the changes of the last round. The reviewer is right that the three "runs" share one seed, that the new claim about initialisation was stated too strongly, and that several cheap analyses were missing. We have done the analyses and toned down the claims now, and set out below what still needs GPU time.

All new numbers are computed by `experiments/round2_analysis/analyze_round4.py` from the saved embeddings of runs 2 and 3; its outputs are in `experiments/round2_analysis/results_round4/`.

---

## Major comments

### R1. Same seed, and run 1

**(a) Same seed.** We agree. Section 4.3 now states that all three runs use `TRAIN_SEED = 42`, share initialisation, batch order and augmentation, and differ only through non-deterministic GPU kernels, so their spread is a lower bound on the variation between independent seeds. Table 4's caption says the same, and that the standard deviation is over these three runs. We removed the statement that distillation is "possibly less variable than training from scratch". The only conclusion we now draw from the three runs is that distillation is better than fine-tuning; whether it beats training from scratch is explicitly left open.

**[AUTHOR ACTION]** Run `TRAIN_SEED = 43` and `44` (notebook sessions 2–3), with the main pipelines plus `kd_rand` and `direct`. Varying `SPLIT_SEED` is noted as future work.

**(b) Run 1.** The authors confirm that run 1 used exactly the configuration of runs 2–3: margin m = 0, bicubic resizing of every input to 112×112, and the same learning rates and schedules. Section 4.3 now states this. The run-to-run differences of up to 10–18 points in backbone-validation accuracy that the reviewer noted therefore come from GPU non-determinism alone.

### R2. "Target, not initialisation"

We agree on all three points and have rewritten the claim everywhere:
- **Abstract:** "In one run, a randomly initialised student trained with distillation reached the highest accuracy (69.7%); this comparison is confounded with the training schedule and still needs replication."
- **Highlight 5** no longer mentions it; it now reports the verification result (R4.2).
- **Section 5.3**, finding 1, is now "Distillation helps even without the teacher initialisation", names the schedule confound (20 epochs at learning rate 0.1 vs. 12 epochs at 0.01) and says the result "does not yet show that the teacher initialisation is unhelpful".
- **Section 6.2** presents it as a hypothesis and notes that its Holm-adjusted p-value (0.045) is close to the threshold.
- **Conclusion** says it "needs a schedule-matched control and independent seeds".

**Multiple comparisons (R2.3).** We now report Holm-adjusted p-values for all 15 McNemar tests in the paper (Tables 4 and 5; full list in `results_round4/mcnemar_holm.csv`), and treat adjusted p > 0.05 as not established. After adjustment, distillation vs. fine-tuning stays significant in both runs (5.9×10⁻⁶ and 1.2×10⁻⁵); distillation vs. training from scratch is significant in run 2 (3.4×10⁻⁴) but not in run 3 (1.00); β = 1 vs. β = 0 (0.62) and β = 8 vs. β = 4 (1.00) are not significant.

**[AUTHOR ACTION]** Schedule-matched control (R2.2): teacher-initialised fine-tuning and distillation trained for 20 epochs at learning rate 0.1, and the random-init student repeated over the new seeds.

### R3. Identity-disjointness across the backbone and evaluation sets

We thank the reviewer for this request: the check found a real problem. Results are in the new paragraph "Overlap between the evaluation and backbone identities" (Section 5.6), the Data split and `experiments/round2_analysis/results_round4_leak/`.

- **(i) Image level.** Every one of the 16,418 evaluation images was compared with every one of the 124,534 backbone images (mean-centred 16×16 pixel cosine). For 231 evaluation images (1.4%) the nearest backbone image exceeds 0.99 (227 exceed 0.999). They belong to five evaluation identities.
- **(ii) Identity level.** For each evaluation identity, the HR-teacher centroid was compared with every backbone identity's. 11 pairs (10 evaluation identities) are more similar than the evaluation identity's most similar other evaluation identity.
- **Two evaluation identities are backbone identities under another name.** One is filed under a romanised stage name in the evaluation set and under the Sino-Vietnamese reading of the same name in the backbone set (centroid cosine 0.90; 159 of 239 images above 0.99). The other has given and family names in reverse order (0.80). In addition, 54 photographs are filed under one evaluation identity and under a differently named backbone identity (photographs of both people, or labelling errors). The other nine flagged pairs have different names; they were not inspected visually (some may be relatives or look-alikes), and the paper says so.
- **Effect.** We repeated every analysis of runs 2 and 3 without the two identities and without every remaining evaluation image above 0.99 to a backbone image (78 identities, 3,185 test images). No linear-probe accuracy of a learned pipeline changes by more than 0.6 points (run 3: distillation 67.7%, scratch 67.3%, fine-tuning 64.4%; run 2: 68.0%, 64.2%, 64.5%). None of the 15 Holm-adjusted McNemar tests changes its verdict at 0.05, and the linear-probe ranking is unchanged in both runs. The overlap therefore explains none of the results, but the Data split no longer states that no evaluation identity appears in the backbone set; it says what was found.

Within the evaluation set, the two duplicated photographs are now removed (minor 4).

### R4. Analyses from the saved embeddings

**R4.1 Probe grid.** The grid is now {0.01, 0.1, 1, 10, 100, 1000}. With the larger grid, every learned 16×16 pipeline except one still selects C = 10, which is now an interior value; the compute-matched direct model selects C = 1, and the HR teacher tested directly on 16×16 images in run 2 selects C = 100 (+1.2 points). **No ranking changes.** All tables use the new grid.

**R4.2 Embedding analysis and verification.** New Table 7 and a rewritten Section 6.1. The results contradict our earlier interpretation, and we now say so:
- **Separation d'** between same- and different-identity cosine similarities is higher for distillation (1.42 / 1.43 in runs 2 / 3) than for training from scratch (1.28 / 1.31) or fine-tuning (1.26 / 1.26).
- **Whitened nearest centroid:** whitening with enrolment statistics raises centroid accuracy by 3.4–8.3 points for the adapted pipelines. Distillation then becomes the best of the three (64.9% / 65.2%). The plain centroid result was hiding the gain because the embedding space is anisotropic.
- **1:1 verification** over all test pairs: distillation raises ROC AUC by 0.02–0.03 over both baselines in both runs (0.845 / 0.851 vs. ≤ 0.831). However, TAR at FAR = 10⁻³ stays below 10% for every 16×16 pipeline, and we report it as such.

We therefore withdraw the reading that distillation "adds linearly separable information without tightening identity clusters". The gain is modest but real, and the plain cosine centroid is too crude a measure to show it.

### R5. Breadth

**[AUTHOR ACTION]** The restoration baseline (notebook section 8c) is ready and will be run as soon as GPU quota allows. For the additional axis, the authors will choose between (a) a public pretrained teacher (the reviewer's preference), (b) a second resolution and (c) TinyFace.

### R6. Ethics

**[AUTHOR ACTION]** The authors are requesting a determination from the institution's ethics committee and will state it, together with the applicable data-protection basis, in the Ethics statement.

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
2. *Seeds 43 and 44?* Planned for the next version (R1a).
3. *Teacher-init students at 20 epochs and LR 0.1?* Planned (R2.2).
4. *Evaluation identities with a backbone match?* Planned (R3).
5. *Ranking with C > 10?* Unchanged (R4.1).
