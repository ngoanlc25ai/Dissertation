# Peer Review Report — Round 3

**Manuscript title:** Cross-Resolution Feature Distillation for Face Recognition at 16×16 Pixels: An Identity-Disjoint Study
**Target journal (stated by the authors):** Computer Vision and Image Understanding (CVIU)
**Authors:** Chi Ngoan Le, Hoang Vinh Truong, Quang Minh Le, Viet Tuan Le
**Material reviewed:** at commit `f44d911` (merge of PR #5):
- `PhD_Dissertation/elsarticle-template-num.tex`
- `PhD_Dissertation/Review/Response_to_Reviewer_Round2.md`
- the revised figures
- `experiments/kaggle/README.md` and the notebook configuration
- `experiments/round2_analysis/results_seed42/summary.md` and `results_run3/summary.md`

**Review date:** 11 December 2026

---

## Recommendation

**Major revision.** The remaining work is now short and well defined, and most of it is cheap.

This is a substantial and honest revision, and I thank the authors for it:
- Every `[AUTHOR CHECK]` placeholder is resolved.
- The implementation is fully specified, and the analysis code is public.
- The paper now separates within-run significance (McNemar) from between-run variation.
- The authors **withdrew a claim of their own** (distillation > training from scratch) once the new runs did not support it.
- The requested controls were run.

The manuscript is now technically careful, and its claims are mostly calibrated to the evidence. Few revisions do this well.

I still cannot recommend acceptance yet, for three reasons:

1. **The "three training runs" are not independent seeds.** All three use `TRAIN_SEED = 42`; they differ only through GPU non-determinism. Run 1 also appears to come from a different configuration (R1).
2. **The paper's most striking new claim rests on one run and is confounded.** The claim is that "the gain comes from the distillation target, not from the teacher initialisation." It is stated as established in the Abstract, Highlights and Conclusion (R2).
3. **For an empirical study, the breadth is still thin:** one private dataset, one resolution, a teacher trained from scratch, and no external baseline. The restoration baseline is implemented but has not been run (R5). The identity-disjointness of a web-scraped dataset also needs to be checked (R3), and the ethics position needs an institutional decision (R6).

Items R1, R3 and R4, and most of R2, can be done with the existing notebook or from the saved embeddings.

---

## 1. Assessment of the responses to Round 2

| Round 2 comment | Status | Remarks |
|---|---|---|
| **N1** Contribution and novelty | ✅ Resolved | The paper now clearly presents itself as an empirical study and credits Massoli et al. for the objective. The contribution list is appropriate. |
| **N2.1** Seeds / McNemar | ⚠️ Partially | McNemar tests were added and are interpreted correctly. However, the three runs are repeated runs of the same seed, not independent seeds (R1). |
| **N2.2** Published baseline | ❌ Not done | Stated as limitation (ii). |
| **N2.3** Public benchmark | ❌ Not done | Stated as limitation (i). |
| **N2.4** Restoration baseline | ❌ Not run | It is implemented in the notebook (section 8c). See R5. |
| **N2.5** Per-identity statistics, near-duplicates | ✅ Resolved | Table 6 and the † columns in Table 3. |
| **N3** Reproducibility | ✅ Resolved | The paper is now fully specified. I also appreciate that the authors corrected three places where the earlier text did not match the code. See R4 for the probe grid. |
| **N4** Controls | ⚠️ Done, but interpreted too strongly | See R2. |
| **N5** Near-duplicates | ✅ Resolved | The argument is now correct, and the two cross-identity duplicates were inspected. See R3 for an extension. |
| **N6** Centroid vs. probe | ⚠️ Partially | A plausible interpretation is given but not tested. A cheap test is possible (R4.2). |
| **N7** Teacher capacity | ⚠️ Acknowledged | Discussed in Section 6.3 and listed as limitation (iii). |
| **N8** Ethics, data provenance | ⚠️ Transparent but unresolved | See R6. |
| **Minor 1–14** | ✅ Resolved | A few follow-ups are listed in Section 3 below. |

---

## 2. Major comments

### R1. The three "training runs" are not independent seeds, and run 1 may not be comparable

**(a) Same seed.** According to Section 4.3, `experiments/kaggle/README.md` and the notebook, all three runs use `SPLIT_SEED = TRAIN_SEED = 42`. The runs therefore share:
- the weight initialisation,
- the batch order (`seed = TRAIN_SEED * 1000 + ep`),
- the augmentation sequence.

They differ only through non-deterministic GPU kernels (`cudnn.benchmark = True`). This is a narrower source of variation than a change of seed. The standard deviations in Table 4 (e.g. 0.3 points for distillation) are therefore likely to *underestimate* the true run-to-run variability, and the claim that distillation is "possibly less variable than training from scratch" (Section 5.2) is not supported. The notebook already supports `TRAIN_SEED = 43, 44` (README, sessions 2–3). Please run these and report them as independent seeds. If possible, also vary `SPLIT_SEED`: with 10 identities per group, the choice of the 80 evaluation identities is itself a source of variance that the current design cannot see.

It is notable that direct LR training varies by 2.7 points *even under the same seed*. This makes independent seeds more important, not less.

**(b) Run 1 versus runs 2–3.** The training curves of run 1 (Fig. 6 of the Round 1 and Round 2 versions) differ very strongly from those of run 3 (current Fig. 6):

| Validation accuracy on backbone identities | Run 1 (previous Fig. 6) | Run 3 (current Fig. 6) |
|---|---|---|
| HR teacher, epoch 30 | ≈ 61% | ≈ 79% |
| Distillation, epoch 12 | ≈ 54% | ≈ 64% |
| Fine-tuning, epoch 12 | ≈ 44% | ≈ 61% |
| Direct LR, epoch 20 | ≈ 43% | ≈ 60% |

Differences of 10–18 points in the training curves are hard to attribute to GPU non-determinism alone. They suggest that something in the configuration or data pipeline changed between run 1 and the later runs: the experiment name now contains `m0_lrresize`, and Section 3.2 mentions an earlier preliminary run with *m* = 0.3. Please confirm that run 1 used exactly the configuration described in Section 4.3. If it did not, run 1 should be removed from Table 4 and from the "2.8–3.9 points in each of three runs" claim in the Abstract and Highlights. It should be replaced by an independent-seed run.

### R2. "The gain comes from the distillation target, not from the teacher initialisation" is not yet established

This conclusion appears in the Abstract, Highlight 5, Section 5.3 (finding 1), Section 6.2 and the Conclusion ("the teacher's weights are not useful as a starting point"). Three problems limit it:

1. **A single run.** The comparison rests on run 3 only. Section 6.2 says so, but the Abstract, the Highlights and the Conclusion do not. In run 3, the random-init student beats the direct LR model by 2.5 points (p = 0.001) and the teacher-init distillation student by 1.8 points (p = 0.010). The paper itself shows that the scratch baseline moves by 2.7 points between runs with the same seed. As Section 5.2 correctly explains, a within-run McNemar p-value says nothing about between-run variation.
2. **Confounded training schedules.** The random-init student is trained for **20 epochs at learning rate 0.1**. The teacher-init students (fine-tuning and distillation) are trained for **12 epochs at learning rate 0.01**, with a quarter-epoch warm-up. The comparison therefore varies initialisation, learning rate and training length at the same time. It is quite possible that the teacher-initialised students are simply under-trained for the new input domain. Fig. 6(b) shows their validation curves still rising at epoch 12. To separate initialisation from schedule, please add teacher-init fine-tuning and distillation trained with the scratch schedule (20 epochs, learning rate 0.1), or at least with 20 epochs.
3. **Multiple comparisons.** Table 5 and Section 5 report about ten McNemar tests on the same test set, and several conclusions rest on p ≈ 0.01–0.08. A Holm (or similar) correction should be reported, or the borderline results described as exploratory.

**Requested:** repeat the random-init distillation and direct LR models over the independent seeds from R1, add the schedule-matched control above, and rephrase the Abstract, Highlight 5 and Conclusion until the result is replicated. For example: "in one run, a randomly initialised student trained with distillation reached the highest accuracy (69.6%)".

### R3. Identity-disjointness of a web-scraped dataset should be verified, not assumed

The central protocol claim is that the 80 evaluation identities are never seen by the backbones. For images scraped from the web and filed by name across four countries, the same person can end up under two identity folders. Common causes are romanisation variants, stage names versus legal names, and group photos. The authors have already found one such case *within* the evaluation set: the same photograph filed under two people (Section 5.6). The same can happen *across* the backbone and evaluation sets, which would break the identity-disjoint protocol.

Please run the near-duplicate check **between evaluation images and backbone images**, not only within the evaluation identities. Ideally, also check identity-level similarity: for each evaluation identity, the closest backbone identity by HR-teacher centroid similarity, with manual inspection of the top pairs. Report how many evaluation identities have a suspicious backbone match, and remove them or show that the results do not change. Both checks run on the existing data and models.

### R4. Two analyses that can be done from the saved embeddings

1. **The probe's regularisation grid is too narrow.** Every learned pipeline in both analysed runs selects *C* = 10, the **largest value in the grid** {0.01, 0.1, 1, 10} (see the `C chosen` column in `results_seed42/summary.md` and `results_run3/summary.md`). When the optimum sits at the edge of the grid, the probe is effectively under-tuned for every pipeline. Since the paper's main gains appear *only* with the linear probe (Section 6.1), please extend the grid (e.g. to 100 and 1000) and confirm that the ranking holds. This takes minutes from the saved embeddings.
2. **Test the centroid/probe interpretation, and add verification.** Section 6.1 suggests that distillation adds linearly separable information without tightening identity clusters. This can be checked directly from the embeddings:
   - Compare intra- and inter-identity cosine similarity distributions (or a Fisher ratio) across pipelines.
   - Add a nearest-centroid classifier on *whitened* or LDA-projected embeddings, which sits between the two current classifiers.
   - The surveillance motivation and the paper's own conclusion ("the benefit … depends on a classifier being trained on enrolment images … not … open-set verification") make a **1:1 verification** result on the 80 evaluation identities (ROC; TAR at FAR = 10⁻² and 10⁻³) highly informative. It needs no new training.

   If distillation does not help verification, that is a useful negative finding and should be reported as such.

### R5. Breadth required by the empirical-study framing

The authors chose framing (b), which I support. The value of an empirical study, however, lies in how far its findings generalise. At present the study uses one private dataset, one resolution and one teacher trained from scratch (about 79% validation accuracy on its own identities). It includes no external method: no published cross-resolution baseline, no public benchmark and no restoration pipeline. All of this is honestly listed in limitations (i)–(iii), (vi) and (viii). Still, a limitations list cannot by itself make up for the core of an empirical study.

For the next version I ask for the **restoration → recognition baseline (N2.4)**, which is already implemented, plus **at least one** of the following:
- **(a)** the main pipelines with a **public pretrained teacher**, e.g. an ArcFace ResNet-50 trained on MS1MV2 or WebFace. Public weights exist, and Section 6.3 already argues that this could change the conclusions;
- **(b)** a **second resolution** (8×8 or 32×32), for which the data already exist; or
- **(c)** closed-set identification on **TinyFace**.

Option (a) is the one I consider most informative.

### R6. Ethics and data protection need an institutional decision

I appreciate the transparency of the new Collection paragraph and Ethics statement. As now stated, however, the study uses:
- images of identifiable people scraped from the web,
- with no licence,
- with no consent,
- with **no ethics review sought**,
- to build and evaluate a **face recognition** system that the paper itself says can be misused.

Biometric data used to identify people is widely treated as a special category of personal data (e.g. Art. 9 of the EU GDPR), and comparable rules exist in many other jurisdictions. Celebrity face datasets assembled this way have been withdrawn in the past (e.g. MS-Celeb-1M and MegaFace). Blurring Fig. 1 and not redistributing the images are good steps, but they do not replace a review.

I ask the authors to obtain at least a **determination from their institution's ethics committee** (approval or a documented exemption) and to state it. They should also confirm that storing and processing the images complies with the data-protection law that applies to their institution. Whether the current position is acceptable is ultimately the editor's decision under the journal's policy on research involving people. I flag it here so the editor can decide early.

---

## 3. Minor comments

1. **Section 6.2, "never better than training from scratch".** This is not accurate: in run 2, fine-tuning reaches 64.5% and direct LR 64.4% (Table 4). Please write "not better" or "never clearly better".
2. **Section 5.3, finding 3, and the Abstract.** Validation accuracy does not rise monotonically with β: β = 2 gives 66.0% and β = 4 gives 65.9% (Table 5). Moreover, differences of 0.1–0.9 points on 1,640 validation images correspond to only about 2–15 images. Say that accuracy "tends to increase" with β, and note that the selection of β = 8 over β = 2 or 4 is not resolved by this validation set. Also consider selecting β on the backbone validation images (1,218 images of the training identities), so that the evaluation identities are not used for any model choice.
3. **The ArcFace head with *m* = 0** is a normalised-softmax (NormFace/CosFace with *m* = 0) classifier, not ArcFace. Please simplify Eq. 1 to the form actually used, cite the normalised-softmax literature, and avoid calling the models "ArcFace-trained". The failure to converge with *m* = 0.3 on 609 identities is worth one sentence of explanation: the notebook already uses a margin warm-up, so was it applied in the preliminary run?
4. **Cross-identity duplicate.** The same photograph filed under two people is a labelling error or a group photo. Since the evaluation identities are only 80, please remove or relabel it rather than keep it, and state which.
5. **Response letter vs. manuscript.** The letter says that removing near-duplicates lowers accuracy by "0.5–0.9 points"; the manuscript (correctly, per Table 3) says 0.4–0.9. Please align them.
6. **Table 4 caption.** State explicitly that the three runs share the same seed (until R1 is addressed). Report what "SD" is computed over.
7. **Fig. 6.** Since the controls are drawn in grey without labels, the 42-epoch curve and the random-init distillation curve cannot be told apart. Please label them, or give them distinct line styles.
8. **Fig. 2.** The x-axis now has only two categories, so the figure adds little to Table 3. Consider removing it, or keep it only if 8×8 or 32×32 results are added (R5b).
9. **Fig. 1 (blurred).** The right-hand columns are meant to show the 16×16 LR inputs, but after blurring they look identical to the HR columns. Show the true 16×16 inputs unblurred: at that resolution they are hardly identifiable. Alternatively, drop the LR columns and say so in the caption.
10. **Compilation.** The manuscript now uses the `cas-sc` class, which is not included in the repository. The reviewer could not compile it locally (the class is not part of a standard TeX installation without the `els-cas-templates` package). Please add `cas-sc.cls` and `cas-common.sty` to the submission folder, or state the required package in the README. Please also rename the main file (it is still `elsarticle-template-num.tex`) and move the unused `elsarticle` templates and `.bst` files into `_not_for_submission/`.
11. **`\cortext[cor1]` with `\cormark[1]`.** In the CAS class, the label of `\cortext` should match `\cormark`; use `\cortext[1]{Corresponding author.}`. Please check that the footnote appears in the PDF.
12. **References.** Ge et al. (2020), Shin et al. (2022) and Cheng et al. (2019) look correct. I was not able to verify the two arXiv identifiers of 2026 (Carraro et al., arXiv:2605.14166; Tang et al., arXiv:2606.29198); please double-check them. Cite NormFace if comment 3 is adopted.
13. **Abstract** (246 words) and **Highlights** (68–74 characters each) meet the CVIU limits. After R1 and R2, the Highlights "in each of three runs" and "gives the best accuracy (69.6%)" will probably need to change.

---

## 4. Questions to the authors

1. Did run 1 use the same configuration (margin, margin warm-up, input resizing, learning rates) as runs 2 and 3? If not, what differed? (R1b)
2. Why were seeds 43 and 44 not run, given that the notebook supports them? Are they planned for the next version?
3. Do the teacher-initialised students still lag behind the random-init student when trained for 20 epochs at learning rate 0.1? (R2.2)
4. How many evaluation identities have a near-duplicate image, or a highly similar identity centroid, in the backbone set? (R3)
5. Does the ranking of the pipelines change when *C* > 10 is allowed? (R4.1)

---

## 5. Confidential comments to the editor

The authors have engaged seriously over three rounds. The paper has turned from an internally inconsistent draft into a careful and honest empirical study, and the authors withdrew a claim of their own when the data did not support it. This deserves credit.

My remaining scientific concerns are concrete and mostly cheap to address:
- independent seeds, with the configuration of run 1 confirmed;
- a schedule-matched control for the new "target versus initialisation" claim;
- a cross-split identity check;
- probe and verification analyses from the saved embeddings;
- the restoration baseline that is already implemented;
- one more axis of generality, preferably a public pretrained teacher.

The ethics position is the one issue that is not technical. Faces of identifiable people were scraped from the web without licence, consent or ethics review in order to build a face recognition system. The authors state this openly, but I believe the journal should require at least an institutional ethics determination before acceptance. This is the editor's decision, and I raise it now so that it does not hold up the paper later.

---

*Reviewer 1*
