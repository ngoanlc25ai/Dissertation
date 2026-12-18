# Peer Review Report — Round 4

**Manuscript title:** Cross-Resolution Feature Distillation for Face Recognition at 16×16 Pixels: An Identity-Disjoint Study
**Target journal (stated by the authors):** Computer Vision and Image Understanding (CVIU)
**Authors:** Chi Ngoan Le, Hoang Vinh Truong, Quang Minh Le, Viet Tuan Le
**Material reviewed** (all at commit `ee478d0`, merge of PR #9):
- `PhD_Dissertation/manuscript.tex`, compiled with `latexmk -pdf` to 25 pages;
- `PhD_Dissertation/Review/Response_to_Reviewer_Round3.md`;
- the revised figures;
- the outputs in `experiments/round2_analysis/results_round4/` and `results_round4_leak/`.

**Review date:** 18 December 2026

---

## Recommendation

**Minor revision.** Two conditions must be met before acceptance: the institutional ethics determination (R6, still in progress) and the second axis of generality that the authors propose (8×8, see C4).

This revision answers almost every point of Round 3, and in several places it goes further than I asked:
- **Independent seeds.** Two independent seeds were added.
- **A schedule-matched 2×2 design.** It separates the teacher's initialisation from its distillation target.
- **Multiple comparisons.** A Holm correction is applied over all 29 tests.
- **Verification and embedding analyses.** These overturned the authors' own earlier interpretation of the centroid/probe gap, and they say so plainly.
- **The restoration baseline**, now included.
- **A cross-split overlap check.** It found a real problem (two evaluation identities are backbone identities under different spellings), and the authors report it openly together with a full sensitivity analysis.

I checked the main numbers against the CSV outputs in the repository (`run3a`, `run3_sched`, `run_s43`, `run_s44`, `run3_C`, `mcnemar_holm_29.csv`) and found them consistent with the manuscript.

The study now supports its central finding well. Adding the distillation target to an LR student gives a consistent gain of about 3 points over fine-tuning: it holds in four runs with saved predictions, it survives Holm correction, it survives removal of the overlapping identities, and it appears in identification as well as verification. The remaining comments are mostly about matching the wording to the evidence, one presentation choice that follows from the overlap finding, and two formal requirements.

---

## 1. Assessment of the responses to Round 3

| Round 3 comment | Status | Remarks |
|---|---|---|
| **R1a** Same seed | ✅ Resolved | The text now explains the same-seed runs correctly, and two independent seeds were added. See C5 for how the summary statistics should be reported. |
| **R1b** Run 1 configuration | ✅ Resolved | The authors confirm that run 1 used the same configuration as the later runs, and Section 4.3 now says so. |
| **R2.1** One run | ✅ Mostly resolved | The random-init student is replicated in three runs. The teacher-init students at the scratch schedule are still single runs (C2). |
| **R2.2** Schedule confound | ✅ Resolved | The 2×2 design is exactly the right control. Finding 2 (the fine-tuning deficit comes from its schedule) is a useful and well-supported clarification. |
| **R2.3** Multiple comparisons | ✅ Resolved | The Holm correction is applied over all 29 tests. |
| **R3** Cross-split identity check | ✅ Done; presentation to adjust | An important finding, reported transparently. See C1. |
| **R4.1** Probe grid | ✅ Resolved | *C* = 10 is now an interior value of the grid, and the ranking is unchanged. |
| **R4.2** Embeddings, verification | ✅ Resolved | The new results are convincing, and the authors corrected their own interpretation. See C6 for small additions. |
| **R5** Restoration baseline | ✅ Resolved | A clear negative result. See minor comment 6. |
| **R5** Second axis | ⏳ Pending | My answer to the authors' question is in C4. |
| **R6** Ethics | ⏳ In progress | The statement in the manuscript still says "No ethics committee approval was sought" (C3). |
| **Minor 1–13** | ✅ Resolved, except minor 13 | The Abstract is now **314 words**, over the CVIU limit of 250. See C3. The response letter says the limits are still met. |

---

## 2. Remaining comments

### C1. Make the cleaned evaluation set the primary one, and finish the overlap inspection

The overlap check shows that **two of the 80 evaluation identities are backbone identities** under different spellings. In addition, 54 photographs are filed under an evaluation identity and under a differently named backbone identity, and nine further flagged pairs have not yet been inspected.

The title and protocol of the paper rest on the claim "identity-disjoint". The main results should therefore be computed on the set that actually satisfies it. At present, the cleaned set (78 identities, 3,185 test images) appears only as a sensitivity analysis, while every table and figure still uses all 80 identities, including the two that the backbones were trained on.

The authors already have the scripts and the results (`results_round4_leak/`). The switch should therefore cost little, and the sensitivity analysis shows that no conclusion changes. I ask the authors to:

1. **Report the cleaned set as the primary evaluation** in Tables 3–7 and Figs. 2–4. The full 80-identity results can move to a sensitivity paragraph, so the structure is the reverse of now.
2. **Inspect the nine remaining flagged pairs visually.** This takes minutes, and only the authors can do it. Remove any that are the same person, and report the outcome, e.g. "*k* of 9 were the same person and were removed; the others are look-alikes or relatives".
3. **Make the "Overlap" paragraph its own subsection.** At present it starts inline at the end of the near-duplicate subsection, without a line break. It is one of the most useful methodological lessons of the paper: identity-disjoint splits by folder name are not enough for web-scraped celebrity data. A sentence in the Introduction or the Conclusion would help other researchers.

### C2. Separate "no detectable effect" from "no effect" for the initialisation claim

The 2×2 control is the strongest new result, but the wording goes beyond the evidence. The Abstract says that starting from the teacher "changes accuracy by at most 0.1 points"; Section 5.3 says that it "changes nothing"; Highlight 4 and the Conclusion state that the gain comes "not [from] the teacher's weights". These statements rest on:
- **single runs** of the two teacher-initialised students at the scratch schedule;
- **non-significant McNemar tests**, which cannot show equivalence.

From the discordant counts in `mcnemar_holm_29.csv`, the 95% confidence intervals for the paired differences (reflecting test-set sampling only) are:

| Comparison (run 3, *n* = 3,285) | Difference | 95% CI |
|---|---|---|
| Distillation: teacher init vs. random init (20 ep.) | −0.03 pp | [−1.4, +1.3] |
| No distillation: teacher init vs. random init (20 ep.) | +0.12 pp | [−1.4, +1.7] |
| Teacher init: distillation vs. no distillation (20 ep.) | +2.3 pp | [+0.8, +3.7] |
| Random init: distillation vs. no distillation (20 ep.) | +2.4 pp | [+1.0, +3.9] |

The data therefore exclude a large effect of initialisation, but not one of 1–1.5 points, which is more than half the size of the target effect. Run-to-run variation, which is about 1–3 points for these models (Table 4), widens this further.

**Requested:**
- **Rephrase the claim** in the Abstract, Highlight 4, Section 5.3 and the Conclusion, e.g. "the teacher initialisation had no detectable effect (+0.1 and 0.0 points; 95% CI about ±1.5 points), whereas the distillation target added 2.3–2.4 points".
- **Report these intervals** in Table 5.
- **If GPU time allows, train the two teacher-initialised scratch-schedule students also with seeds 43 and 44.** The teachers of those runs already exist. This is the cheapest way to turn the 2×2 design into a replicated result. If this is not feasible, limitation (vii) already says what is missing, and the wording change above is sufficient.

### C3. Formal requirements

1. **Abstract length.** The Abstract is now 314 words, while the CVIU Guide for Authors allows at most 250. It needs to be cut by about 65 words. A suggestion: drop the sentence on run counts and the separate sentence on the scratch comparison, and report only the gain over fine-tuning, the 2×2 result, verification and restoration.
2. **Ethics statement.** The statement still says "No ethics committee approval was sought for this study". As noted in Round 3, an institutional determination (approval or a documented exemption), together with the data-protection basis for storing and processing the images, is a precondition for acceptance in my view. I am glad it is in progress. Please update the statement once it is obtained. Until then my recommendation stays conditional on it.
3. **Compilation.** With the bundled `cas-sc.cls`, the manuscript compiles to 25 pages, but LaTeX reports an error: ``File `thumbnails/cas-email.jpeg' not found``. Please add the `thumbnails/` folder from the CAS template package (the e-mail and ORCID icons), so that a clean build has no errors. The 117 pt overfull box in the title block (source line 95) should also be checked in the PDF.

### C4. The second axis of generality (answer to the authors' question)

The authors argue that a public pretrained teacher (option a) may have been trained on some of the evaluation identities. This is a fair concern: MS1MV2 and WebFace are web-scale celebrity datasets, and the overlap that the authors found within their own data shows how easily such leaks happen. I accept this argument, and I agree that limitation (iii) states it correctly.

**Option (b), 8×8, meets my request**, provided that:
- it includes the three adapted pipelines (scratch, fine-tuning, distillation), so that the main finding is tested at a harder resolution;
- it includes the **2×2 design at the scratch schedule** (random/teacher initialisation × with/without distillation), since that is now the paper's most specific claim;
- the results are reported **whatever they show**. If the target effect disappears or reverses at 8×8, that is a useful finding for an empirical study and should be stated plainly. The Abstract and Conclusion should then speak of 16×16 only;
- it uses at least the cleaned evaluation set (C1). Two independent seeds would be welcome but are not required, provided the limitation says so.

Option (c), TinyFace, can stay as future work.

### C5. Report statistics over independent seeds separately

Table 4 gives mean ± SD over five runs, of which three share one seed. This mixes two sources of variation: GPU non-determinism and different seeds. The paper itself explains why same-seed runs underestimate the variation (Section 4.3). Please add a second summary over **three independent seeds**: run 3, as the pre-specified reference run, plus seeds 43 and 44. The five-run mean can stay as descriptive context.

Also, Table 4 is now set with `\resizebox`, and its font is far below the body text size in the compiled PDF (page 12). Please split it into two tables, one with accuracies and one with McNemar tests, or transpose it.

### C6. Small additions to the embedding and verification analysis (Table 7)

1. **Put the independent-seed results in Table 7.** Table 7 shows runs 2 and 3, which share a seed. The values for seeds 43 and 44 are only in the text. Since the independent seeds are the stronger evidence, please give them columns in the table instead, or in addition.
2. **Add uncertainty.** For the differences in AUC and *d′* between distillation and the best baseline, please give a bootstrap confidence interval over identities, for at least one run.
3. **State the practical caveat in the Abstract.** TAR at FAR = 10⁻³ stays below 10% for every 16×16 pipeline. This is an important practical result for the surveillance motivation of the paper: no pipeline studied here is usable for 1:1 verification at operational false-accept rates at this resolution. The Abstract reports the AUC gain, so it should also mention this, to avoid overstating the verification result.

---

## 3. Minor comments

1. **Section 5.3, first paragraph.** It still says "we select β by linear-probe accuracy on the validation split of the evaluation identities". Section 3.3, Table 5 and finding 4 now describe two selection rules and conclude that any β between 1 and 8 helps. Please make the first paragraph consistent with this.
2. **Section 6.2.** The proposed mechanism (the student "must rebuild its early layers") is reasonable, but it is presented almost as a finding. Please label it as a hypothesis. A simple test, which is optional, would be to compare early-layer representations of the teacher-initialised and random-initialised students after training (e.g. with CKA).
3. **The Conclusion** says "A 2×2 control … showed". Please use "indicated" instead (see C2).
4. **Highlights.** Highlight 4 should follow the rewording in C2. All Highlights are within 85 characters.
5. **Agreement between models.** In the 2×2 design, the two distillation students have the same accuracy (69.7%) but disagree on 499 of the 3,285 test images (15%). The paper could mention this briefly: two models of equal accuracy can still make different errors, which is a reason to report run-to-run variation, as the paper now does.
6. **Restoration baseline.**
   - It was run in seeds 43 and 44 but not in run 3, the reference run for Tables 3 and 5. Please state this in the caption of any table or figure that places it next to run-3 results.
   - Limitation (viii) could also mention the stronger variant: fine-tuning the recogniser on restored images. The current baseline applies an HR teacher that has never seen restored faces.
7. **The highlights page** produced by the class lists the authors without spaces after the commas ("Chi Ngoan Le,Hoang Vinh Truong,…"). This probably comes from the CAS class. Please check it in the final PDF.
8. **Response letter, minor 13.** The letter says the Abstract is within the limit; it is not (C3.1). Please re-check all CVIU limits after the next edit.

---

## 4. Questions to the authors

1. Of the nine flagged pairs with different names, how many turn out to be the same person after visual inspection? (C1)
2. Can the two teacher-initialised scratch-schedule students be trained with seeds 43 and 44? (C2)
3. Will the 8×8 experiment include the 2×2 design? (C4)
4. When do you expect the ethics determination? (C3.2)

---

## 5. Confidential comments to the editor

Over four rounds this manuscript has become a careful, honest and well-controlled empirical study. Its main finding, that a distillation target consistently helps an LR student, is replicated across independent seeds, survives multiple-comparison correction, and holds for identification and verification. The authors repeatedly corrected their own earlier claims when new data contradicted them.

What remains:
- wording that matches the evidence (C2);
- making the cleaned, truly identity-disjoint evaluation set the primary one (C1);
- the Abstract length (C3.1);
- the 8×8 experiment that the authors themselves propose (C4).

None of these requires another full review cycle. I would be happy to check them in a short final round.

The one non-technical condition is the ethics determination (C3.2). The authors are obtaining it. I recommend that acceptance be made conditional on it.

---

*Reviewer 1*
