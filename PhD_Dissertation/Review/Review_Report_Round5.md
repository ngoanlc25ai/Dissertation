# Peer Review Report — Round 5

**Manuscript title:** Cross-Resolution Feature Distillation for Face Recognition at 16×16 Pixels: An Identity-Disjoint Study
**Target journal (stated by the authors):** Computer Vision and Image Understanding (CVIU)
**Authors:** Chi Ngoan Le, Hoang Vinh Truong, Quang Minh Le, Viet Tuan Le
**Material reviewed** (all at commit `89b4803`, merge of PR #11):
- `PhD_Dissertation/manuscript.tex`, compiled with `latexmk -pdf` to 27 pages with no errors;
- `PhD_Dissertation/Review/Response_to_Reviewer_Round4.md`;
- `experiments/round2_analysis/results_round5/` (exclusion rule, test results, sensitivity and bias checks, 8×8 results);
- the history of the exclusion-rule commit `a03d667`.

**Review date:** 18 December 2026

---

## Recommendation

**Accept, subject to two conditions:**
1. the institutional ethics determination (C3.2 of Round 4), which is still pending;
2. the small corrections listed in Section 1, which do not need another round of review.

Once the ethics statement is completed, I do not need to see the manuscript again. The editor can check the corrections.

All substantive requests of Round 4 have been met:

- **C1, the cleaned evaluation set.** It is now the primary evaluation. I checked the repository history: commit `a03d667` contains only `EXCLUSION_RULE.md` and the list of excluded image ids. It contains no accuracies, tests or figures, and every result on the reduced set comes from later commits. Taking the union over the three teachers' flags is more conservative than I suggested. Reporting that the flagged set changes between teachers (10, 10 and 8 identities; only 5 flagged by all three) is useful in itself. The bias check shows no significant difference between excluded and kept identities. The sensitivity analysis correctly compares differences and rankings, not absolute accuracies.
- **C2, wording of the initialisation claim.** The claim is now stated as "not detected", with confidence intervals in Table 5.
- **C3.1 and C3.3, formal issues.** Abstract: 248 words, counting each formula as one word. Highlights: 67–78 characters. The build is clean.
- **C4, the 8×8 experiment.** It was run with the full 2×2 design and is reported as it came out, including the result that the target's gain is not significant after Holm adjustment. This is the kind of reporting an empirical study needs.
- **C5 and C6, statistics and the embedding table.** Three-seed statistics are given. Table 4 is set at full size. Table 8 covers all four runs, with bootstrap intervals for the *d′* and AUC gains. The verification caveat is in the Abstract and the Conclusion.

I checked the main numbers in the Abstract, Tables 4–6 and Table 8, and in Sections 5.3, 5.4 and 5.9, against `mcnemar_holm_33.csv`, `sensitivity_80_78_67.csv`, `bias_check_excluded_vs_kept.csv` and the `results.csv` files of runs 2 and 3, seeds 43 and 44, and the 8×8 run. They are consistent.

---

## 1. Remaining corrections (no further review needed)

### C1. Limitations contradict Section 5.4 and are misnumbered

- **Limitation (vi)** still reads: "Results are reported only at 16×16; we have not run the pipelines at 8×8 or 32×32." This contradicts Section 5.4 and Table 6. Suggested text: "Results are reported at 16×16 and, for the 2×2 design only, at 8×8; we have not run the pipelines at 32×32."
- **The numbering:** two items are labelled **(ix)**. The second (face detection and alignment) should be **(x)**.

### C2. Two small wording points on the 67-identity 2×2 design

On the cleaned set, teacher-initialised fine-tuning at the scratch schedule is 1.5 points *below* the scratch model (95% CI [−3.2, 0.1]). On all 80 identities it was 0.1 points above. This has two consequences for the wording:

1. **Section 5.3, finding 2,** says that "most of the deficit of fine-tuning comes from its schedule". On 67 identities, the longer schedule recovers 1.5 of the 3.1-point deficit (65.9% → 67.4%, against 69.0% for the scratch model). That is about half, not most. Please write "about half", or describe it as "a large part" and give the numbers. The same applies to "mostly" in Section 6.2 and the Conclusion.
2. **The target effect in the teacher-initialised column.** It is larger (4.0 points) than in the random-initialised column (2.5 points) partly because the teacher-initialised fine-tuning cell is lower. Please add one sentence to finding 1 saying this. A useful way to say it: the interaction between initialisation and target (about +1.5 points) is not significant, and the difference between 80 and 67 identities in this single-run contrast (+0.1 vs. −1.5) shows how much one run can move. This also supports limitation (vii).

**Optional:** training the two teacher-initialised scratch-schedule students with seeds 43 and 44 would settle this. I do not make it a condition, because the wording now matches the evidence.

### C3. Ethics statement (condition for acceptance)

The Ethics statement correctly says that the study was not reviewed before data collection and that a determination has been requested from the ethics committee of Ho Chi Minh City Open University. The decision (approval or documented exemption, with its reference number) and the data-protection basis still have to be added. The `[AUTHOR CHECK]` placeholder in this paragraph, currently visible in the PDF, then has to be removed. Before submission, please also set `\showauthorchecksfalse`. The template is set up so that any unresolved placeholder then stops compilation, which is a good safeguard.

### C4. Minor points

1. **Section 5.9, sensitivity paragraph.** The paragraph applies a Holm correction within the 29 tests that exist on all three evaluation sets. The main text and tables, however, use the 33-test family. This is a reasonable choice, but please say explicitly that the values quoted there (e.g. 0.41 and 0.22 for seed 44) are adjusted within the 29-test family, so that readers do not compare them with Table 4. With all 33 tests, the values are 0.52 and 0.28. In the response letter, the same values appear without this qualification.
2. **Section 5.7 (near-duplicates).** The first paragraph still reports percentages on all 3,287 test images of the 80 identities, while the second uses the 67-identity set. Please label the first paragraph as computed on all 80 identities, or recompute it on the 2,752 test images.
3. **Modified class file.** The author separator was changed in the bundled `cas-common.sty`. This is harmless, but Elsevier's production system uses its own copy of the class, so the change will not carry over. It would be cleaner to revert it and, if the highlights page matters, mention the issue to the editorial office. In any case, do not rely on modified template files for the final article.
4. **Response letter, C1.** The letter refers to "the 11 newly excluded identities"; the paper says "the 11 identities that the rule excludes beyond the two known cases". These are the same 11 identities (13 excluded minus the 2 known cases). Using the paper's wording in both places would avoid confusion.

---

## 2. Confidential comments to the editor

The manuscript has turned into a careful, transparent empirical study over five rounds. The authors:
- defined and committed an exclusion rule before computing any result on the cleaned evaluation set, which I verified in the repository history;
- replicated their main finding across independent seeds;
- applied a multiple-comparison correction to every test in the paper;
- reported negative and weaker-than-hoped results as they came out (no gain over scratch at the main schedule in two of four runs; no significant target effect at 8×8 after correction).

The central finding is well supported for what the paper claims. Adding an HR-teacher distillation target to an LR student consistently improves 16×16 face recognition over fine-tuning, and at a matched schedule over training from scratch. The authors also identify a methodological pitfall that is relevant to the field: splitting web-scraped celebrity data by identity folder does not make it identity-disjoint.

I recommend acceptance once the ethics determination is in the Ethics statement and the small corrections above are made. The ethics determination is the only condition I consider essential. Whether a determination issued after data collection is acceptable under the journal's policy is the editor's decision.

---

*Reviewer 1*
