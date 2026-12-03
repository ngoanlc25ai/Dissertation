# Peer Review Report — Round 2

**Manuscript title (revised):** Cross-Resolution Feature Distillation for Identity-Preserving Face Recognition at 16×16 Pixels
**Previous title:** Identity-Preserving Face Super-Resolution via Multi-Prior Landmark Guidance and ArcFace Embedding
**Authors:** Chi Ngoan Le, Hoang Vinh Truong, Quang Minh Le, Viet Tuan Le
**Material reviewed:** `PhD_Dissertation/elsarticle-template-num.tex` and `PhD_Dissertation/Review/Response_to_Reviewer_Round1.md` at commit `f4134bc` (merge of PR #2, branch `revision/round1-kd-scope`). The manuscript was compiled with `latexmk -pdf` and gives 25 pages in review mode.
**Review date:** 3 December 2026

---

## Recommendation

**Major revision.**

The authors took the Round 1 report seriously. The scope now matches the experiments (option b of M1). All unsupported numbers are gone. The protocol is described honestly as closed-set identification. The wording is measured, and the reference list is clean and relevant. The revised paper is far more coherent than the first version, and I thank the authors for that.

The revision, however, is **incomplete as submitted**. The manuscript still contains **29 `[AUTHOR CHECK]` placeholders**. These cover the core of the method (backbone, embedding dimension, ArcFace *s* and *m*, the distillation loss actually used and its weight β, how a 16×16 input enters the network), the whole training setup, the ethics and data statements, and every experiment requested in Round 1. In this state the method cannot be reproduced or evaluated, and an editor would normally return the paper before review.

The rescoping also creates a new concern (N1). The method is now distillation of final embeddings from an HR teacher. This is a known technique, so the paper's contribution depends on the strength of its empirical study. That raises the bar for the very experiments that are still missing.

---

## 1. Assessment of the responses to Round 1

| Round 1 comment | Status | Remarks |
|---|---|---|
| **M1** Method–experiment mismatch | ✅ Resolved | The title, Abstract, Introduction, contributions and Section 3 now describe the study that was run. The SR framework has moved to related work. Well done. |
| **M2** Unsupported headline numbers | ✅ Resolved | Every number in the Abstract, Highlights and Conclusion can be traced to Table 3 or Section 5. |
| **M3** No comparison with prior work | ❌ Not resolved | The comparison is only acknowledged as a limitation (Section 5.6). No published baseline, no restoration → recognition baseline and no public benchmark were added. See N1 and N2. |
| **M4** Method under-specified | ⚠️ Partially | The SR-specific points no longer apply. Eqs. 1–3 are a clear formulation, but every quantity that makes it concrete is still a placeholder (Section 3.1–3.3, 4.3). |
| **M5.1** Single runs, no significance test | ⚠️ Partially | Single runs are now stated honestly, but no seeds, splits or McNemar test were added. |
| **M5.2** Unequal training budget | ✅ Resolved in text | Section 5.5 and the Fig. 6 caption now discuss it. A compute-matched control is still missing (see N4). |
| **M5.3** "Catastrophic forgetting" | ✅ Resolved | Now a clearly labelled hypothesis. |
| **M5.4** Approximate per-identity statistics | ❌ Not resolved | Still "approx." values read from the figure (Section 5.2). |
| **M5.5** Demographic claims | ⚠️ Partially | The body text is appropriately softened, but "best in 7 of 8 groups" is still in the Abstract and the Highlights (see minor comment 3). |
| **M6.1–6.2** Identity and image counts | ⚠️ Partially | Table 2 now accounts for the 708 / 141,107 totals by group, but the 19 identities and 155 images outside both splits are still unexplained. |
| **M6.3** Source, licence, consent, ethics | ❌ Not resolved | The Ethics statement and the Collection paragraph are placeholders. Fig. 1 still shows identifiable faces. **This blocks acceptance.** |
| **M6.4** Curation and degradation details | ⚠️ Partially | Synthetic degradation is now acknowledged. The detector, aligner, de-duplication and kernel are placeholders. |
| **M6.5** Accuracy without near-duplicates | ❌ Not resolved | See N5. |
| **M6.6** "Zero leakage" / verification | ✅ Resolved | Section 3.5 describes the protocol precisely. |
| **M7** References | ✅ Mostly resolved | The list is now 27 entries, all cited, and the foundational works were added. Eight 2026 entries are still incomplete (marked in red). |
| **Minor 1–14** | ✅ Mostly resolved | The remaining issues are the journal name, the e-mail address, the ORCIDs and the content of the declarations. |

---

## 2. New or remaining major comments

### N1. With the new scope, the contribution and novelty must be stated clearly

The revised method (Eqs. 2–3) trains an LR student with an ArcFace loss plus a cosine loss to a frozen HR teacher's embedding of the same face. This is essentially the cross-resolution feature-matching scheme already studied by Massoli et al. [massoli2020crossres] and related to Ge et al. [ge2019selective] and Shin et al. [shin2022attention], which the paper now cites. The paper does not say what is new compared with these works.

Two framings are possible:
- **(a) A new method.** Then the paper needs a clear technical difference from these works, and a direct comparison with at least one of them under the same protocol.
- **(b) An empirical study** of HR→LR transfer strategies on an Asian-face dataset. Then the study itself must be thorough: several seeds, at least one public benchmark (TinyFace, SCface or QMUL-SurvFace), more than one resolution (8×8 and 32×32 are already generated), and a restoration → recognition baseline.

The current manuscript has neither the novelty needed for (a) nor the breadth needed for (b). Please choose one and state it explicitly in the Introduction and the contribution list. Contribution 3 ("feature distillation as the strongest of the five pipelines") is a finding, not a contribution, unless it holds beyond one run on one dataset.

### N2. The requested experiments are still missing

The response letter turns nearly every substantive request into an **[AUTHOR ACTION]**. Most of them must be completed before the paper can be judged:

1. **At least three seeds (or random 70/10/20 splits)**, reported as mean ± std, for the three adapted pipelines, plus McNemar's test on the paired predictions. The KD advantage is 2.5 points in linear probe and **0.2 points** with nearest centroid. Without variance estimates these numbers cannot be interpreted.
2. **At least one published cross-resolution baseline** under the same protocol (see N1).
3. **At least one public LR benchmark.** TinyFace has a standard identification protocol and would fit the closed-set framing well.
4. **A restoration → recognition baseline.** The response letter notes that the repository already contains GFPGAN/CodeFormer notebooks. Restoring the 16×16 test images and passing them through the HR teacher with the same classifiers is cheap, and it addresses the motivation given in the Introduction.
5. **Exact per-identity statistics** and **accuracy without near-duplicate test images** (see N5).

Items 1, 4 and 5 use data and code the authors already have. I consider them the minimum for the next round.

### N3. The method is not reproducible

Every concrete setting is missing: the backbone, embedding dimension *d*, ArcFace *s* and *m*, β and how it was chosen, whether *L_KD* really is the cosine distance between final embeddings (Eq. 2), how the 16×16 input is fed to a network initialised from a 128×128 teacher (upsampling or a modified stem), the linear-probe classifier and its regularisation, and the optimiser, schedule, batch size, augmentation and hardware.

The answer to the input question also changes how Table 3 should be read. If the LR images are bicubic-upsampled to 128×128, then "HR model, direct LR test" is a reasonable baseline. If the stem is modified, that baseline needs explaining. Please also say whether the same hyperparameter search for the linear probe was done for every pipeline. The KD advantage appears almost only with the linear probe (N6), so an uneven tuning budget would be a confound.

### N4. Controls needed to support the claim that distillation helps

The fine-tuning and distillation pipelines differ only in the *L_KD* term: same initialisation, same 12 epochs. That makes them a clean ablation, and the authors should present them as one. Two further controls are needed to separate the effect of the teacher's *initialisation* from that of the *distillation target*:

- **Random initialisation + KD:** the from-scratch LR model trained with Eq. 3 for 20 epochs.
- **A compute-matched baseline:** e.g. direct LR trained for 42 epochs, or with the same number of gradient steps as teacher + student.

A small **sensitivity analysis over β**, including β = 0, which should reproduce fine-tuning, would also show how robust the gain is.

### N5. The near-duplicate argument addresses the wrong comparison

Section 5.4 argues that, because only 3.8% of test images are near-duplicates, they cannot explain the 35.3-point gap between distillation and the 1-NN pixel classifier. That is correct, but it is not the comparison that matters. The paper's claims rest on the **2.5-point** gap between distillation and training from scratch, and the **1.4-point** gap between scratch and fine-tuning. A 3.8% subset of near-duplicates *could* account for differences of this size if the pipelines handle them differently. Please report Table 3 with these images removed.

The numbers also show that 3.8% of test images have a near-duplicate in the training set, but only 3.7% have one *of the same identity*. About 0.1% (roughly three images) therefore match an image of a *different* identity at cosine similarity above 0.99. This may indicate label noise or the same person filed under two identities. Please check these cases.

### N6. Interpreting the nearest-centroid and linear-probe results

With nearest-centroid classification, the three adapted pipelines are within 1.2 points of each other (57.7 / 57.5 / 56.5), while the linear probe separates them by up to 3.9 points. The revised text notes this (Section 5.1, item 3) but does not explain it. A plausible reading is that distillation does not improve the *geometry* of the embedding space (what the centroid classifier measures) but adds linearly separable information that a trained probe can use. Please discuss this, and check whether it still holds once seeds and probe tuning are controlled (N2.1, N3). It matters because the title and Abstract present the gain as a property of the embeddings.

### N7. The teacher itself appears weak; please comment

In Fig. 6(b), the HR teacher reaches only about 61% Top-1 on the 1,218 validation images of its own 609 training identities after 30 epochs. Meanwhile its training loss falls to almost zero (Fig. 6a). This suggests strong overfitting or a small backbone. It matters for the interpretation: distilling from a weak teacher may give different conclusions than distilling from a standard pretrained recognition model (e.g. an ArcFace ResNet-50 trained on MS1MV2 or WebFace). Please report the teacher's capacity. Please also consider, at least as an additional experiment, a teacher pretrained on a large public dataset. In practice that is the setting most practitioners would use.

### N8. Ethics and data provenance (still blocking)

The image source, licence, consent and ethics-approval status are all placeholders, and Fig. 1 still shows the faces of what appear to be real, possibly well-known, people. This is a precondition for publication, not an optional addition. If consent or a clear licence cannot be documented, Fig. 1 must be replaced, e.g. with blurred faces or faces from a licensed public dataset. The Data availability statement must also say what can and cannot be shared.

---

## 3. Minor comments

1. **Title.** "Identity-preserving face recognition" is redundant: recognition is identity matching by definition. The phrase is left over from the SR framing. A suggestion: *"Cross-Resolution Feature Distillation for Face Recognition at 16×16 Pixels: An Identity-Disjoint Study"*.
2. **Fig. 5 (demographic breakdown).** The axis labels read "Chinese boys / girls", "Japan boys", "Korea girls" and so on. Please use "male/female" for adults, and use either country names or nationality adjectives consistently, as in Table 2 and the text. The legend still says "(proposed)", while the text says "(ours)". Please harmonise the pipeline names across all figures, Table 1 and Table 3 (e.g. "HR model (no adaptation)" vs. "HR model, direct LR test").
3. **Abstract and Highlights.** "Best in seven of the eight country–gender groups" (Abstract; Highlight 4) is stronger than the softened discussion in Section 5.3, given 10 identities per group and single runs. Remove it from the Abstract and Highlights, or add the uncertainty.
4. **Fig. 2.** The line joining the HR model's 16×16 and 128×128 points implies a trend between two resolutions that were not measured. Either add the 32×32 and 8×8 points (the data exist) or drop the lines and use markers only. The overlapping markers at 16×16 are also hard to read.
5. **Fig. 6.** As requested in Round 1 (minor 12), mark epoch 12 in panel (b). Rename the axis label "%" to "Top-1 validation accuracy (%)". The panel title "Monitor accuracy" should match the text ("validation accuracy").
6. **Fig. 4.** The caption says the whiskers show the minimum and maximum. Please give *n* = 80 per box and report the exact medians and quartiles in the text or a table (Round 1, M5.4).
7. **Raw-pixel baseline.** Logistic regression on raw pixels gives almost the same accuracy at 16×16 (31.8%) and at 128×128 (31.9%). Please explain this briefly (e.g. regularisation strength, PCA, or the probe's capacity). Otherwise it looks like a possible implementation artefact.
8. **Table 1.** "HR teacher (ceiling)" and "HR model, direct LR test" are the same trained model evaluated at two resolutions. Consider merging them into one row with two test resolutions, so readers do not think two models were trained.
9. **Section 3.3.** State explicitly whether the ArcFace classification head (the class weights) of the student is initialised from the teacher, re-initialised, or frozen.
10. **Section 3.5.** State how the classifier validation split (1,640 images) is used: early stopping, choosing the regularisation strength, or not at all.
11. **References.** Please verify the bibliographic details of the added works against the published versions, especially the LNCS volume and page numbers of Shin et al. (ECCV 2022) and Cheng et al. (ACCV 2018). Complete the eight 2026 entries marked in red.
12. **Overfull box.** One 1.6 pt overfull `\hbox` remains at source lines 302–303 (Section 5.1, item 2).
13. **The `\authorcheck` mechanism** is a good idea for internal use. Please make sure the submitted PDF is compiled with `\showauthorchecksfalse`, so that no red placeholder text can be left in the PDF.
14. **Housekeeping.** `TSP_template.tex` and the unused figure `fsr-identity-pipeline.png` are still in the submission folder. Remove them from the submission package to avoid confusion.

---

## 4. Questions to the authors

1. How exactly is a 16×16 image fed to a network initialised from the 128×128 teacher?
2. Is the HR teacher trained only on the 609 backbone identities, or initialised from a public pretrained model?
3. Does the gain of distillation over fine-tuning persist when β is varied, and what does β = 0 give?
4. Were the classifier hyperparameters tuned separately for each pipeline, and how?
5. What are the 19 identities and 155 images that are in neither split?
6. Which of the Round 1 experiments do you plan to add, and on what time scale?

---

## 5. Confidential comments to the editor

The authors have responded constructively, and the paper is now honest and internally consistent. That is a real improvement. However, the revised version passes almost every substantive request to future work, and it still contains 29 author placeholders, including the ethics and data statements. I recommend that the authors be asked to resubmit only once these are completed.

With the new scope, the technique is close to published cross-resolution distillation work. The paper's value therefore depends on a thorough empirical study (multiple seeds, a public benchmark, a published baseline and a restoration baseline). As it stands, the study is a single run on a private dataset. I would be happy to review a version that includes at least N2.1, N2.4, N2.5, N3 and N8.

---

*Reviewer 1*
