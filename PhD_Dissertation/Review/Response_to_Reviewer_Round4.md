# Response to Reviewer 1 — Round 4

**Manuscript:** Cross-Resolution Feature Distillation for Face Recognition at 16×16 Pixels: An Identity-Disjoint Study
**Revised source:** `PhD_Dissertation/manuscript.tex` (builds with `latexmk -pdf manuscript.tex`; the `thumbnails/` folder is now included)

> **Summary of this revision.** All results now use the cleaned evaluation set of 67 identities. The exclusion rule was agreed with the reviewer and committed before any result on this set was computed. The 80-identity results have moved to a sensitivity analysis. The initialisation claim is reworded with confidence intervals. The formal requirements are fixed. The 8×8 experiment with the full 2×2 design is added (Section 5.4, Table 6). **One item is still open:** the institutional ethics determination (C3.2), which is in progress.

We thank the reviewer for the fourth report and for discussing the exclusion rule with us before we applied it.

All new numbers come from `experiments/round2_analysis/analyze_round4.py`, run on the saved embeddings with the image list in `results_round5/excluded_img_ids_67.txt`; the outputs are in `experiments/round2_analysis/results_round5/`.

---

## C1. Cleaned evaluation set as the primary one

**Exclusion rule (agreed with the reviewer).**
- Instead of a visual inspection of the nine remaining pairs, we exclude every evaluation identity that the identity-level check flags.
- The rule is stated in `results_round5/EXCLUSION_RULE.md`. It was committed to the repository before any accuracy, test or figure on the reduced set was computed (commit `a03d667`, 18 December 2026). The paper states this in Section 4.2, "Exclusion rule".

**Teacher dependence (reviewer's point 2).**
- The check depends on the teacher that computes the centroids. The teachers of run 3, seed 43 and seed 44 flag 10, 10 and 8 identities. Only five identities are flagged by all three.
- The rule therefore uses the **union over the three teachers: 13 identities**. **67 identities remain**, with 2,752 test images. Section 5.9 reports this.
- The paper now says that only two of the excluded identities are known to be the same person; the others are excluded because they *may* be the same person or a very similar one.

**Primary results.** Tables 3–8 and Figs. 2–4 now use the 67 identities. The only exception is the backbone-validation curves of Fig. 5, which do not depend on the evaluation set. Run 1 has no saved predictions, so it can only be evaluated on all 80 identities. It has left Table 4 and is reported in the sensitivity paragraph.

**Sensitivity (reviewer's point 3): differences and rankings, not absolute accuracies.** Section 5.9 explains why absolute accuracies on 67, 78 and 80 identities are not comparable: the number of classes, the chance level and the difficulty all change.
- The ranking of the main pipelines is the same on all three sets in every run.
- Distillation vs. fine-tuning: +3.0 to +3.8 points on 80 identities, +3.2 to +3.7 on 67.
- Distillation vs. scratch: +0.3 to +3.3 points on 80 identities, +0.6 to +4.2 on 67.
- Two of the 29 Holm-adjusted tests change their verdict between 80 and 67 identities, both with seed 44:
  - fine-tuning vs. scratch: 0.018 → 0.41;
  - random-init vs. 12-epoch distillation: 0.0063 → 0.22.
- The table is in `results_round5/sensitivity_80_78_67.csv`.

**Bias from the exclusion (reviewer's point 4).** We compared, on all 80 identities, the per-identity accuracy of the 11 newly excluded identities with the 67 that remain.
- Distillation: 66.9% vs. 67.2% in run 3, and 1.2–2.4 points lower in the other three runs.
- No difference is significant for any main pipeline in any run (Mann–Whitney, p ≥ 0.20; `bias_check_excluded_vs_kept.csv`).
- The paper states this in one sentence (Section 5.9).

**Groups (reviewer's point 5).**
- Fig. 4 gives the number of identities under each group: 6 to 10.
- The caption states that group points are means over identities, whereas overall accuracies are means over test images.
- The text notes that the Japanese female and Thai male groups have only six identities each.

**Overlap as its own subsection (C1.3).** It is now Section 5.9. The Conclusion adds the lesson: splitting web-scraped celebrity data by identity folder does not make it identity-disjoint.

**What changes on 67 identities.** The main conclusions are unchanged; only the numbers move.

| Linear probe (%) | Run 2 | Run 3 | Seed 43 | Seed 44 | 3 seeds | 4 runs |
|---|---|---|---|---|---|---|
| Scratch | 66.2 | 69.0 | 66.5 | 67.4 | 67.6 ± 1.3 | 67.3 ± 1.2 |
| Fine-tuning | 66.7 | 65.9 | 65.8 | 65.5 | 65.7 ± 0.2 | 66.0 ± 0.5 |
| Distillation | 70.4 | 69.6 | 69.5 | 68.7 | 69.2 ± 0.5 | 69.5 ± 0.7 |

## C2. "No detectable effect" instead of "no effect"

- **Rewording.** The Abstract, Highlight 4, Sections 5.3 and 6.2 and the Conclusion now say that no effect of the teacher initialisation was *detected*. The Conclusion uses "indicated".
- **Confidence intervals.** Table 5 has a new column with the paired difference to the reference and its 95% confidence interval. On the 67 identities:

| Comparison (run 3, *n* = 2,752) | Difference | 95% CI | p_H |
|---|---|---|---|
| No distillation: teacher vs. random init (20 ep.) | −1.5 | [−3.2, +0.1] | 0.76 |
| Distillation: teacher vs. random init (20 ep.) | 0.0 | [−1.5, +1.4] | 1.00 |
| Random init: distillation vs. none | +2.5 | [+0.9, +4.1] | 0.039 |
| Teacher init: distillation vs. none | +4.0 | [+2.5, +5.5] | 7.6×10⁻⁶ |

  The text states that the intervals exclude a benefit of the teacher initialisation larger than about 1.4 points, but that they come from one run and do not exclude a small effect of either sign.
- **Replication with seeds 43 and 44 (optional).** We have not trained the two teacher-initialised scratch-schedule students with seeds 43 and 44. Limitation (vii) says so. We can add them after the 8×8 run if the reviewer considers it important.

## C3. Formal requirements

1. **Abstract.** Rewritten to 248 words, counting each formula as one word. It now includes the verification caveat (C6.3) and the 8×8 result.
2. **Ethics.** The statement no longer says that approval was not sought. It now says that the study was not reviewed before data collection and that a determination from the ethics committee of Ho Chi Minh City Open University has been requested; the decision will be stated there. **In progress**, with the supervising professor.
3. **Compilation.**
   - The `thumbnails/` folder from the CAS template is now in the repository. A clean build has no errors.
   - We checked the 117 pt overfull box in the title block in the PDF. It comes from the class's title box and has no visible effect.

## C4. 8×8 experiment

**Done** (Section 5.4, Table 6). We repeated the 2×2 design at 8×8 with the run-3 teacher: scratch, teacher-initialised fine-tuning, and random- and teacher-initialised distillation, all at the scratch schedule (20 epochs, LR 0.1). The run uses seed 42 and the same 67 identities, and the analysis is identical to 16×16.

| Linear probe (%), 8×8 | No distillation | Distillation |
|---|---|---|
| Random initialisation | 53.9 | 56.5 |
| Teacher initialisation | 54.2 | 56.0 |

We report the result as it came out:
- **Initialisation:** no detectable effect again. +0.3 points without distillation [−1.4, +2.0], −0.5 with it [−2.1, +1.0]; Holm p = 1.00 for both.
- **Distillation target:** +2.6 points from random initialisation [+0.9, +4.3], unadjusted p = 0.0035; +1.7 points from the teacher [0.0, +3.4], unadjusted p = 0.049. **Neither survives Holm adjustment over the 33 tests** (0.063 and 0.64). The paper says that the evidence for the target is weaker at 8×8 than at 16×16.
- **Embeddings and verification:** the gain is clearer. d′ rises from 1.02–1.03 to 1.20–1.21 and AUC from 0.773–0.774 to 0.806–0.808. TAR@FAR=10⁻³ stays at or below 5.2%.
- **Changes in the paper:**
  - The Abstract and Conclusion say that the same pattern appears at 8×8 without significance after adjustment.
  - A new limitation (ix) says that the 8×8 experiment is a single run with one seed.
- **Multiple comparisons:** the four 8×8 tests join the Holm family, which now has 33 tests. All adjusted p-values in Tables 4 and 5 and in the text are updated; no verdict changed. Full list: `results_round5/mcnemar_holm_33.csv`.

## C5. Statistics over independent seeds

- Table 4 now gives mean ± SD over the three independent seeds (run 3, seed 43, seed 44) and, as context, over all four runs.
- Table 4 is no longer resized. The McNemar tests are in a lower block, one row for b/c and one for p_H, so the table is set at the normal font size.

## C6. Embedding and verification analysis

1. **Table 8** (embedding analysis, formerly Table 7) now has columns for runs 2 and 3 and seeds 43 and 44, for d′, whitened centroid accuracy, AUC and TAR@FAR=10⁻³.
2. **Uncertainty.** In run 3, a bootstrap over identities (200 resamples) gives, for distillation minus the better of the two baselines: d′ +0.112, 95% CI [0.083, 0.135]; AUC +0.020, [0.015, 0.025]. Both intervals exclude zero. Section 6.1 reports them.
3. **Abstract** now says that the true accept rate at FAR = 10⁻³ stays below 10% for every 16×16 pipeline. The Conclusion says the same.

## Minor comments

1. **Section 5.3, first paragraph:** now describes both β selection rules.
2. **Section 6.2:** the early-layer explanation is now labelled as an untested hypothesis. The CKA test was not done.
3. **Conclusion:** uses "indicated".
4. **Highlights:** reworded. All are still within 85 characters.
5. **Agreement between models:** Section 6.2 notes that the two distillation students of the 2×2 design reach the same accuracy but disagree on 429 of 2,752 test images (16%).
6. **Restoration baseline:**
   - The text and limitation (viii) state that it was run with seeds 43 and 44, not in run 3.
   - Limitation (viii) now mentions the stronger variant of fine-tuning the recogniser on restored images.
7. **Highlights page:** the class joined the author names with "," and no space. We changed the separator in the bundled `cas-common.sty`; the page now reads "Chi Ngoan Le, Hoang Vinh Truong, …".
8. **Limits:** re-checked after this edit: Abstract 248 words (≤ 250); Highlights ≤ 85 characters.

## Answers to the questions

1. *Nine flagged pairs?* By agreement, not inspected visually. All flagged identities, under any of the three teachers, are excluded (C1).
2. *Teacher-initialised students with seeds 43 and 44?* Not yet. They are optional; we can add them after the 8×8 run (C2).
3. *Will 8×8 include the 2×2 design?* Yes, and it is now reported (C4).
4. *Ethics determination?* Requested; we will state it as soon as it is issued (C3.2).
