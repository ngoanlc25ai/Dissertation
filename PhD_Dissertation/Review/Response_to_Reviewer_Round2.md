# Response to Reviewer 1 — Round 2

**Manuscript:** Cross-Resolution Feature Distillation for Face Recognition at 16×16 Pixels: An Identity-Disjoint Study
**Target journal:** Computer Vision and Image Understanding (CVIU), research article
**Revised source:** `PhD_Dissertation/elsarticle-template-num.tex` (now on the Elsevier CAS `cas-sc` template recommended by CVIU)

> **Status of this revision.** N2.1 (three training runs with McNemar tests), N2.5 (near-duplicates and per-identity statistics), N3, N4 (all controls) and N8 are complete. The restoration baseline (N2.4) is implemented but not yet run because of GPU quota; the manuscript lists it as a limitation. A public benchmark and a re-implemented published baseline (N2.2, N2.3) are not part of this revision. All numbers are computed from saved embeddings with `experiments/round2_analysis/analyze.py`, and no `[AUTHOR CHECK]` marker remains in the manuscript (`\showauthorchecksfalse` compiles).

We thank the reviewer for the second careful report and for recognising the improvements of the first revision. We agree with the central point: after rescoping, the value of the paper lies in the strength of its empirical study. We now state this explicitly, restructure the paper as a controlled study, and set up the experiments that the reviewer asks for.

---

## Major comments

### N1. Contribution and novelty

**Response.** We adopt framing **(b), an empirical study.** The Introduction now says explicitly that the paper does *not* propose a new distillation method. It states that the student objective follows the cross-resolution feature matching of Massoli et al., and explains that the contribution is a controlled comparison under one protocol. The contributions were rewritten:
1. an identity-disjoint protocol, with the dataset composition and imbalance reported in full;
2. a controlled comparison in which fine-tuning and distillation differ only in the distillation term, so that their comparison is an ablation of it;
3. an analysis of *where* the gain appears (centroid vs. probe, per identity, per group, near-duplicates).

The former contribution 3 ("the strongest of the five pipelines") is now presented as a finding rather than a contribution. Related work now also covers Ge et al. (bridge distillation, TIP 2020), Lu and Ebrahimi (VCIP 2023) and Shi et al. (IJCNN 2024). It explains how our goal (comparison under a fixed protocol) complements methods papers.

Framing (b) also calls for the breadth listed in N2. This revision adds three training runs and all N4 controls; the restoration baseline is implemented but not yet run, and a public benchmark and other resolutions are not included. These gaps are stated as limitations (i), (vi) and (viii).

### N2. Missing experiments

**Response.** The manuscript now has a place for every requested result:
- Table 3 gains columns without near-duplicates (the restoration-baseline row will be added once it is run).
- New Table 4 holds the mean ± std over seeds and the McNemar tests.
- New Table 5 holds the controls.
- New Table 6 holds the per-identity statistics.

We wrote `experiments/round2_analysis/analyze.py`, which computes all of these from saved embeddings. It uses the same classifier protocol for every pipeline. It has been tested on synthetic data (`make_toy_data.py`).

**Status after round 3: three training runs and all controls.** GPU training is not bitwise deterministic, so each complete retraining with seed 42 gives a different model. We now have three complete runs of the teacher and the three adapted pipelines on the same split and test images (run 1: the round-2 manuscript, accuracies only; runs 2 and 3: saved embeddings). Run 3 also contains every N4 control and is the reference run for Tables 3, 5, 6 and Figs. 2–6. Table 4 compares the runs.

| Linear probe (%) | Run 1 | Run 2 | Run 3 | Mean ± SD |
|---|---|---|---|---|
| Direct LR (scratch) | 64.8 | 64.4 | 67.1 | 65.4 ± 1.5 |
| Fine-tuning | 63.4 | 64.5 | 64.6 | 64.2 ± 0.7 |
| Distillation (β = 4) | 67.3 | 67.3 | 67.8 | 67.5 ± 0.3 |

- **Distillation vs. fine-tuning:** +3.9, +2.8, +3.2 points; exact McNemar p = 9.6×10⁻⁶ (run 2) and 8.1×10⁻⁷ (run 3). This gain is consistent.
- **Distillation vs. training from scratch:** +2.5, +2.9, +0.6 points; p = 3.4×10⁻⁴ (run 2) but p = 0.47 (run 3). This gain is **not** consistent, because the scratch model varies by about 3 points between runs.
- We therefore **withdraw the round-2 claim that distillation outperforms training from scratch.** Abstract, highlights, results, discussion and conclusion now state that distillation consistently beats fine-tuning and is at least as accurate as training from scratch, and that more seeds are needed to decide the latter comparison.
- scikit-learn versions change probe values by at most 0.4 points; the paper reports `analyze.py` values for runs 2 and 3.

**Remaining items:**
1. **Three runs of direct LR, fine-tuning and distillation — done** (Table 4). Seeds 43 and 44 would add two more runs and help decide distillation vs. training from scratch (N2.1).
2. **Restoration baseline (N2.4) — not yet run.** The notebook now contains it (section 8c: CodeFormer, w = 0.5, on the bicubically upsampled 16×16 images, restored faces embedded by the run-3 HR teacher, same probe and centroid). GPU quota prevented running it before this version; the manuscript lists it as limitation (viii) until the result is in.
3. **16×16 pixel arrays exported — done;** near-duplicate analysis and per-identity statistics (N2.5) are filled in.

Not included in this revision: a re-implemented published cross-resolution baseline (N2.2) and TinyFace closed-set identification (N2.3); both are listed as limitations (i) and (ii).

### N3. Reproducibility

**Response.**
- **Linear probe.** Section 3.5 now specifies it completely: multinomial logistic regression, with *C* chosen from {0.01, 0.1, 1, 10} by validation accuracy and then refitted on train + val. The same grid and rule are used for every pipeline, which addresses the concern about uneven tuning. `analyze.py` implements exactly this protocol.
- **Input question.** The questions about how the 16×16 input enters the network, and how this affects the "HR teacher, direct LR test" baseline, are now explicit placeholders in Section 3.1.

**Update after checking the experiment code** (`experiments/kaggle/face16_round3.ipynb`): all details are now filled in from the notebook that produced the results.
- **Backbone:** ResNet-18 trained from scratch, with a 512-d embedding layer; 24.0 M parameters in total.
- **Input:** every input (16×16 or 128×128) is bicubically resized to 112×112.
- **Classification head:** an ArcFace head with *s* = 32 and *m* = 0, i.e. normalised softmax. A margin of 0.3 made the teacher collapse in a preliminary run.
- **Distillation:** *L*_KD = 1 − cos between final embeddings, with β = 4. Paired LR and HR images receive identical augmentation. The student's head is copied from the teacher and trained further.
- **Optimisation:** SGD with Nesterov momentum, cosine schedule with warm-up, learning rate 0.1 from scratch and 0.01 when starting from the teacher, batch size 256, weight decay 5e-4, gradients clipped at norm 5, mixed precision.
- **Setup and data:** 2× T4 GPUs, PyTorch 2.11; PIL bicubic downsampling.

Checking the code also revealed three places where the round-2 text **did not match what was actually done**. These are now corrected:
1. The ArcFace margin is 0, not a positive margin.
2. The linear probe's *C* grid is {0.01, 0.1, 1, 10} (not up to 100), and after selection the probe is refitted on **train + val**. The nearest-centroid classifier also uses train + val.
3. The near-duplicate check uses mean-centred pixel vectors and compares each test image with its nearest neighbour among the train + val images.

`analyze.py` was changed to use exactly the notebook's protocol. On synthetic data it reproduces the notebook's accuracy table (11/11 values).

**How β = 4 was chosen.** β = 4 was set heuristically before the experiments, to give the distillation term a weight comparable to the classification loss. It was not obtained by a search, and we say so in Section 3; it remains the main setting. Table 5 now reports a sweep over β ∈ {0, 1, 2, 4, 8} (run 3), with β selected by linear-probe accuracy on the validation split (probe fitted on the training split only) and test accuracy only reported. Validation accuracy rises with β (62.5, 64.1, 66.0, 65.9, 66.8%), so the validation split selects **β = 8**, not 4. On the test split β = 8 reaches 68.7% (β = 4: 67.8%; difference p = 0.08). Every β ≥ 2 is significantly above fine-tuning. The paper states that the heuristic value is not the validation optimum and that larger weights were not tested.

### N4. Controls

**Response.**
- Section 3.4 and the abstract now present fine-tuning vs. distillation as a clean ablation of the distillation term, and note that β = 0 recovers fine-tuning.
- New Section 5.3 and Table 5 set up the requested controls: random initialisation + distillation (20 epochs), compute-matched direct LR (42 epochs = 30 + 12), and a β sweep including β = 0.

All three controls have been run (run 3, Table 5):
- **Distillation from random initialisation** (20 epochs): 69.6%, the best model; above direct LR for the same 20 epochs (67.1%, p = 0.001) and above teacher-initialised distillation (67.8%, p = 0.010). The gain therefore comes from the distillation **target**, not from the teacher initialisation; a new Section 6.2 discusses this.
- **Compute-matched direct LR** (42 epochs): 63.9%, below the 20-epoch model (p = 3.7×10⁻⁵) and below distillation (p = 3.5×10⁻⁶); its training loss reaches nearly zero, so longer training overfits.
- **β sweep:** see N3.

### N5. Near-duplicates

- Section 4.1 now describes the curation: faces were cropped with DeepFace (OpenCV Haar-cascade backend), rotated so the eyes are horizontal, without five-point landmark alignment, and duplicates were **not** removed during curation. The near-duplicate analysis is therefore the only control for duplicates, and it reports both thresholds (3.8% of test images above cosine 0.99, 7.2% above 0.95). The crude detection and alignment are added as limitation (vii).

**Response.** We agree that the earlier argument addressed the wrong comparison. Section 5.6 has been rewritten:
- It now states that near-duplicates rule out only the gap between learned embeddings and raw pixels, not the roughly 3-point gaps between the adapted pipelines that the paper relies on.
- Table 3 now has columns for accuracy without near-duplicate test images.
- The † columns are filled: removing the 124 near-duplicate test images lowers every linear-probe accuracy by 0.5–0.9 points and does not change the ranking (distillation 66.8%, fine-tuning 63.8%, direct LR 63.6%).
- There are two cross-identity near-duplicates. Both link the same two identities, and the 16×16 images are identical pixel for pixel, so one photograph is filed under two people.

The two pairs are 0.06% of the test set and are kept unchanged; the manuscript says so.

### N6. Nearest-centroid vs. linear probe

**Response.** Section 6.1 discusses this, adopting the reviewer's reading. With three runs the pattern is clearer: under the nearest-centroid classifier distillation never improves on the other adapted pipelines (in run 3 it is the lowest), while under the linear probe it consistently beats fine-tuning: distillation appears to add linearly separable identity information rather than changing the geometry of the embedding space. We draw two consequences:
- the benefit depends on a classifier trained on enrolment images, which suits closed-set identification but not open-set verification;
- probe tuning is matched across pipelines (N3), and the gain over fine-tuning holds in all three runs.

The Abstract and Conclusion now report the centroid result alongside the probe result, so the gain is no longer presented as a property of the embeddings alone.

### N7. Teacher capacity

**Response.** New Section 6.3 discusses the teacher's overfitting (about 79% validation accuracy on its own identities in run 3, against near-zero training loss). It explains why a public pretrained teacher could change the conclusions, and lists the teacher as a limitation.

Section 3.2 now gives the teacher's architecture and size: a ResNet-18 body with a 512-d embedding layer, about 24.0 M parameters (12.8 M in the fully connected embedding layer), trained from scratch on the 609 backbone identities only. We did not repeat the experiments with a public pretrained teacher in this round; Section 6.3 and limitation (iii) now state this explicitly.

### N8. Ethics and data provenance

**Response.**
- **Fig. 1.** It now shows a **blurred** version of the samples by default (`\consentconfirmedfalse`), and the caption says the faces are blurred for privacy. The original figure is shown only when the authors switch `\consentconfirmedtrue` after documenting consent or a licence.
- **Statements.** The Ethics and Data availability statements are structured according to CVIU's research-data Option C (deposit, or explain why sharing is not possible).

**Update.** The authors confirmed how the data were obtained, and the statements now say so:
- The images were collected by the authors from publicly accessible web pages and show public figures.
- No licence is held, and no consent was obtained.
- The images are used only for non-commercial research and are not redistributed.

Accordingly, the Data availability statement explains why the images cannot be shared and offers the code (public), plus the split files and model weights on request. The Ethics statement also adds a paragraph on the risk of misuse. Fig. 1 stays blurred.

The Ethics statement now states that no ethics committee approval was sought. Data availability states that the code is public and that the split files and trained weights are available on request. The CRediT statement, competing interests (none), funding (none) and the generative-AI declaration are complete.

---

## Minor comments

| # | Comment | Change |
|---|---|---|
| 1 | Title | Changed to the reviewer's suggestion: *Cross-Resolution Feature Distillation for Face Recognition at 16×16 Pixels: An Identity-Disjoint Study*. |
| 2 | Fig. 5 labels, naming | Axis now reads "China male", "Korea female" and so on, consistent with Table 2. Pipeline names are harmonised across Tables 1/3, Figs. 2–6 and the text ("HR teacher, direct LR test", "HR→LR fine-tuning", "HR→LR distillation (ours)"). Gender labels are defined in Section 4.1, following the SAGER guidance in the CVIU guide. |
| 3 | "7 of 8 groups" in Abstract/Highlights | Removed from both. It stays only in Section 5.5, with the uncertainty discussion. |
| 4 | Fig. 2 lines | Redrawn with markers only and spread out so the markers no longer overlap; the caption explains why there are no lines. No 8×8 or 32×32 results exist; the text now says that all results are at 16×16, and this is listed as limitation (vi). |
| 5 | Fig. 6 | Redrawn from the round-3 run: panel titles "(a) Training loss" and "(b) Validation accuracy", axis "Top-1 accuracy (%)", legend names harmonised; the caption states each pipeline's training length. |
| 6 | Fig. 4 | Redrawn from the round-3 run; caption gives *n* = 80 and the whisker rule; Table 6 gives the exact medians, quartiles and range. Fig. 5 now shows 95% bootstrap intervals over identities. |
| 7 | Raw-pixel baseline | Explained in Section 5.1 from the code: both resolutions are reduced to 128 PCA components, and 128×128 images are first area-averaged to 32×32, so the two feature sets carry almost the same low-frequency information. |
| 8 | Table 1 | The teacher is now one row with two test resolutions. |
| 9 | Student head initialisation | The head is copied from the teacher and trained further (Section 3.3). |
| 10 | Use of the validation split | Specified in Section 3.5: *C* is selected on val, then the probe is refitted on train + val; centroids use train + val. |
| 11 | References | Shin et al. verified against Springer (LNCS 13672, pp. 631–647, doi 10.1007/978-3-031-19775-8_37). Cheng et al. corrected to the 2019 proceedings year (LNCS 11363, pp. 605–621, doi 10.1007/978-3-030-20893-6_38). Ge et al. 2020, Lu & Ebrahimi 2023 and Shi et al. 2024 added after verification. The nine 2026 entries were completed against the publishers' pages: Liao et al. (Appl. Sci. 16(12) 5774, doi 10.3390/app16125774), Fathy et al. (Sci. Rep. 16 7492, doi 10.1038/s41598-026-37573-0), Swetha et al. (CMES 146(3) 34, doi 10.32604/cmes.2026.077293), Liu et al. (Appl. Sci. 16(12) 6221, doi 10.3390/app16126221), Chen et al. (Electronics 15(12) 2562, doi 10.3390/electronics15122562), Huang et al. (Symmetry 18(1) 193, doi 10.3390/sym18010193) and Wang & Wu (PLOS ONE 21(1) e0340378, doi 10.1371/journal.pone.0340378). Carraro et al. (arXiv:2605.14166) and Tang et al. (arXiv:2606.29198) are cited as arXiv preprints. |
| 12 | Overfull box | Resolved. One internal 117 pt warning from the CAS class title block remains; it does not affect the output. |
| 13 | `\authorcheck` | Extended to the `TBD` table cells. With `\showauthorchecksfalse`, any unresolved marker stops compilation. |
| 14 | Housekeeping | `TSP_template.tex`, `Definitions/` and the unused image were moved to `PhD_Dissertation/_not_for_submission/`. The image is the dataset-composition table, now Table 2. |

**CVIU format.** The paper also now follows the CVIU Guide for Authors:
- Elsevier CAS single-column template;
- abstract under 250 words (now 242);
- 5 highlights of at most 85 characters;
- 5 keywords (1–7 allowed);
- the declarations required by CVIU: CRediT, competing interests, Data availability (Option C), the generative-AI declaration, and Acknowledgements directly before the references.

The following will be provided with the submission:
- the highlights file, uploaded separately;
- each figure as a separate file;
- author vitae (≤100 words, with photo);
- the Elsevier declarations tool;
- confirmation of the generative-AI statement.

---

## Questions to the authors

1. *How is a 16×16 image fed to the network?* It is bicubically upsampled to 112×112, the input size of every model (Section 3.1).
2. *Is the teacher trained only on the 609 identities?* Yes. It is trained from random initialisation, without external weights, on the 609 backbone identities only (Section 3.2).
3. *Does the gain persist when β varies; what does β = 0 give?* β = 0 is by definition fine-tuning (Section 3). Table 5 reports β ∈ {0, 1, 2, 4, 8}. The gain grows with β; the validation split selects β = 8, and every β ≥ 2 is significantly above β = 0 (fine-tuning) on the test split.
4. *Were the classifier hyperparameters tuned separately?* No. The notebook applies the same *C* grid and selection rule to every pipeline (Section 3.5).
5. *The 19 identities and 155 images?* These are identities with fewer than 20 images. They are excluded before the split (Section 4.2).
6. *Plan and time scale?* Items (i) seeds, near-duplicates and per-identity statistics and (iii) the N4 controls are done in this revision. The restoration baseline (ii) is implemented and will be run as soon as GPU time is available. TinyFace and a published baseline (iv) are planned for a later revision.
