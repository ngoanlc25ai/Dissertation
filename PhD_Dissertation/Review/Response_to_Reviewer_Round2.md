# Response to Reviewer 1 — Round 2

**Manuscript:** Cross-Resolution Feature Distillation for Face Recognition at 16×16 Pixels: An Identity-Disjoint Study
**Target journal:** Computer Vision and Image Understanding (CVIU), research article
**Revised source:** `PhD_Dissertation/elsarticle-template-num.tex` (now on the Elsevier CAS `cas-sc` template recommended by CVIU)

> **Status of this draft: NOT ready for resubmission.** The reviewer recommends resubmitting only after N2.1, N2.4, N2.5, N3 and N8 are complete. This revision does all the writing, formatting and analysis tooling that can be done without new runs. The remaining items need the authors' training code, data or decisions. They are marked:
> - in the PDF, in red as `[AUTHOR CHECK: …]`, or `TBD` in table cells;
> - in this letter, as **[AUTHOR ACTION]**.
>
> `experiments/round2_analysis/analyze.py` computes every `TBD` number from saved embeddings (see its README). Before resubmission, set `\showauthorchecksfalse`; compilation then fails if any marker is left (minor 13).

We thank the reviewer for the second careful report and for recognising the improvements of the first revision. We agree with the central point: after rescoping, the value of the paper lies in the strength of its empirical study. We now state this explicitly, restructure the paper as a controlled study, and set up the experiments that the reviewer asks for.

---

## Major comments

### N1. Contribution and novelty

**Response.** We adopt framing **(b), an empirical study.** The Introduction now says explicitly that the paper does *not* propose a new distillation method. It states that the student objective follows the cross-resolution feature matching of Massoli et al., and explains that the contribution is a controlled comparison under one protocol. The contributions were rewritten:
1. an identity-disjoint protocol, with the dataset composition and imbalance reported in full;
2. a controlled comparison in which fine-tuning and distillation differ only in the distillation term, so that their comparison is an ablation of it;
3. an analysis of *where* the gain appears (centroid vs. probe, per identity, per group, near-duplicates).

The former contribution 3 ("the strongest of the five pipelines") is now presented as a finding rather than a contribution. Related work now also covers Ge et al. (bridge distillation, TIP 2020), Lu and Ebrahimi (VCIP 2023) and Shi et al. (IJCNN 2024). It explains how our goal (comparison under a fixed protocol) complements methods papers.

**[AUTHOR ACTION]** Framing (b) requires the breadth listed in N2: seeds, a public benchmark, more than one resolution and a restoration baseline.

### N2. Missing experiments

**Response.** The manuscript now has a place for every requested result:
- Table 3 gains columns without near-duplicates and a restoration-baseline row.
- New Table 4 holds the mean ± std over seeds and the McNemar tests.
- New Table 5 holds the controls.
- New Table 6 holds the per-identity statistics.

We wrote `experiments/round2_analysis/analyze.py`, which computes all of these from saved embeddings. It uses the same classifier protocol for every pipeline. It has been tested on synthetic data (`make_toy_data.py`).

**[AUTHOR ACTION]** — minimum for the next round, all using existing data and code:
1. Train `direct_lr`, `finetune` and `kd` with ≥3 seeds and export the embeddings. `analyze.py` then gives mean ± std and the McNemar tests (N2.1).
2. Restore the 16×16 images with the CodeFormer/GFPGAN notebooks already in the repository, embed them with the HR teacher, and export the result as pipeline `restore_codeformer` (N2.4).
3. Export the 16×16 pixel arrays (`pixels/`). This gives the near-duplicate analysis and the exact per-identity statistics (N2.5).

Also needed, for framing (b): a published cross-resolution baseline (N2.2) and TinyFace closed-set identification (N2.3).

### N3. Reproducibility

**Response.**
- **Linear probe.** Section 3.5 now specifies it completely: multinomial logistic regression, with *C* chosen from {0.01, 0.1, 1, 10, 100} by validation accuracy and then refitted. The same grid and rule are used for every pipeline, which addresses the concern about uneven tuning. `analyze.py` implements exactly this protocol.
- **Input question.** The questions about how the 16×16 input enters the network, and how this affects the "HR teacher, direct LR test" baseline, are now explicit placeholders in Section 3.1.

**[AUTHOR ACTION]**
- Backbone and parameter count, *d*, ArcFace *s* and *m*, β and how it was chosen, the exact form of *L*_KD.
- How the 16×16 input enters the network.
- Head initialisation (minor 9).
- Optimiser, schedule, batch size, augmentation, hardware.
- Confirm that the single-run numbers in Table 3 used the protocol of Section 3.5, or recompute them.

### N4. Controls

**Response.**
- Section 3.4 and the abstract now present fine-tuning vs. distillation as a clean ablation of the distillation term, and note that β = 0 recovers fine-tuning.
- New Section 5.3 and Table 5 set up the requested controls: random initialisation + distillation (20 epochs), compute-matched direct LR (42 epochs = 30 + 12), and a β sweep including β = 0.

**[AUTHOR ACTION]** Run these variants and export them as `kd_randinit`, `direct_lr_42ep`, `kd_beta0`, `kd_beta*`.

### N5. Near-duplicates

**Response.** We agree that the earlier argument addressed the wrong comparison. Section 5.6 has been rewritten:
- It now states that near-duplicates rule out only the gap between learned embeddings and raw pixels, not the 2.5- and 1.4-point gaps the paper relies on.
- Table 3 now has columns for accuracy without near-duplicate test images.
- It notes that the 3.8% vs. 3.7% figures imply about three cross-identity near-duplicates, which may indicate label noise. `analyze.py` lists these pairs in `near_duplicates.json` for inspection.

**[AUTHOR ACTION]** Fill the † columns. Inspect the cross-identity pairs and report any label corrections.

### N6. Nearest-centroid vs. linear probe

**Response.** New Section 6.1 discusses this, adopting the reviewer's reading: distillation appears to add linearly separable identity information rather than changing the geometry of the embedding space. We draw two consequences:
- the benefit depends on a classifier trained on enrolment images, which suits closed-set identification but not open-set verification;
- the gain must be confirmed with matched probe tuning and seeds before it is attributed to the embeddings.

The Abstract and Conclusion now report the centroid result alongside the probe result, so the gain is no longer presented as a property of the embeddings alone.

### N7. Teacher capacity

**Response.** New Section 6.2 discusses the teacher's overfitting (about 61% validation accuracy on its own identities against near-zero training loss). It explains why a public pretrained teacher could change the conclusions, and lists the teacher as a limitation.

**[AUTHOR ACTION]** Report the teacher's architecture and parameter count. If possible, repeat the distillation with a public ArcFace teacher (`kd_pretrained_teacher` in the analysis README).

### N8. Ethics and data provenance

**Response.**
- **Fig. 1.** It now shows a **blurred** version of the samples by default (`\consentconfirmedfalse`), and the caption says the faces are blurred for privacy. The original figure is shown only when the authors switch `\consentconfirmedtrue` after documenting consent or a licence.
- **Statements.** The Ethics and Data availability statements are structured according to CVIU's research-data Option C (deposit, or explain why sharing is not possible).

**[AUTHOR ACTION — blocking]** Give the image source, licence or terms of use, consent and ethics-approval status, and decide what data can be shared. Without this the paper cannot be accepted.

---

## Minor comments

| # | Comment | Change |
|---|---|---|
| 1 | Title | Changed to the reviewer's suggestion: *Cross-Resolution Feature Distillation for Face Recognition at 16×16 Pixels: An Identity-Disjoint Study*. |
| 2 | Fig. 5 labels, naming | Axis now reads "China male", "Korea female" and so on, consistent with Table 2. Pipeline names are harmonised across Tables 1/3, Figs. 2–6 and the text ("HR teacher, direct LR test", "HR→LR fine-tuning", "HR→LR distillation (ours)"). Gender labels are defined in Section 4.1, following the SAGER guidance in the CVIU guide. |
| 3 | "7 of 8 groups" in Abstract/Highlights | Removed from both. It stays only in Section 5.5, with the uncertainty discussion. |
| 4 | Fig. 2 lines | Redrawn with markers only and spread out so the markers no longer overlap; the caption explains why there are no lines. **[AUTHOR ACTION, optional]** Add the 8×8 and 32×32 points. |
| 5 | Fig. 6 | Epoch 12 marked with a dashed line; panel title "(b) Validation accuracy"; axis "Top-1 validation accuracy (%)"; legend names harmonised. |
| 6 | Fig. 4 | Caption gives *n* = 80; new Table 6 holds exact medians and quartiles (to be filled by `analyze.py`). |
| 7 | Raw-pixel baseline | **[AUTHOR ACTION]** Explain the 31.8% / 31.9% result (placeholder in Section 5.1). |
| 8 | Table 1 | The teacher is now one row with two test resolutions. |
| 9 | Student head initialisation | **[AUTHOR ACTION]** Placeholder in Section 3.3. |
| 10 | Use of the validation split | Specified in Section 3.5 (selection of *C*). |
| 11 | References | Shin et al. verified against Springer (LNCS 13672, pp. 631–647, doi 10.1007/978-3-031-19775-8_37). Cheng et al. corrected to the 2019 proceedings year (LNCS 11363, pp. 605–621, doi 10.1007/978-3-030-20893-6_38). Ge et al. 2020, Lu & Ebrahimi 2023 and Shi et al. 2024 added after verification. **[AUTHOR ACTION]** Complete the eight 2026 entries still marked in red. |
| 12 | Overfull box | Resolved. One internal 117 pt warning from the CAS class title block remains; it does not affect the output. |
| 13 | `\authorcheck` | Extended to the `TBD` table cells. With `\showauthorchecksfalse`, any unresolved marker stops compilation. |
| 14 | Housekeeping | `TSP_template.tex`, `Definitions/` and the unused image were moved to `PhD_Dissertation/_not_for_submission/`. The image is the dataset-composition table, now Table 2. |

**CVIU format.** The paper also now follows the CVIU Guide for Authors:
- Elsevier CAS single-column template;
- abstract under 250 words (now 242);
- 5 highlights of at most 85 characters;
- 5 keywords (1–7 allowed);
- the declarations required by CVIU: CRediT, competing interests, Data availability (Option C), the generative-AI declaration, and Acknowledgements directly before the references.

**[AUTHOR ACTION]** Prepare for submission:
- the highlights file, uploaded separately;
- each figure as a separate file;
- author vitae (≤100 words, with photo);
- the Elsevier declarations tool;
- confirmation of the generative-AI statement.

---

## Questions to the authors

1. *How is a 16×16 image fed to the network?* **[AUTHOR ACTION]** Section 3.1.
2. *Is the teacher trained only on the 609 identities?* The text currently says it is trained from random initialisation on these identities. **[AUTHOR ACTION]** Confirm.
3. *Does the gain persist when β varies; what does β = 0 give?* β = 0 is by definition fine-tuning (Section 3.3). The sweep is set up in Table 5. **[AUTHOR ACTION]** Run it.
4. *Were the classifier hyperparameters tuned separately?* They are now tuned with one rule for all pipelines (Section 3.5). **[AUTHOR ACTION]** Confirm or recompute the single-run numbers.
5. *The 19 identities and 155 images?* **[AUTHOR ACTION]** Section 4.2.
6. *Plan and time scale?* **[AUTHOR ACTION]** Proposed order:
   - (i) seeds, near-duplicates and per-identity statistics, which need no new method;
   - (ii) the restoration baseline;
   - (iii) the N4 controls;
   - (iv) TinyFace and a published baseline.
