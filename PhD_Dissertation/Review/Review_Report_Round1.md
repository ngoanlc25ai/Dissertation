# Peer Review Report — Round 1

**Manuscript title:** Identity-Preserving Face Super-Resolution via Multi-Prior Landmark Guidance and ArcFace Embedding
**Authors:** Chi Ngoan Le, Hoang Vinh Truong, Quang Minh Le, Viet Tuan Le
**Manuscript source reviewed:** `PhD_Dissertation/elsarticle-template-num.tex` (commit `10c345f`), compiled to a 19-page preprint
**Article type:** Original research article
**Review date:** 3 December 2026

---

## Recommendation

**Major revision** (bordering on *reject and resubmit*).

The manuscript tackles a relevant problem: recognising faces in very low-resolution (16×16) images while keeping identity information. Its evaluation also has real strengths: an identity-disjoint backbone/evaluation split, per-identity and demographic breakdowns, and a check against pixel memorisation. However, the method the paper proposes (Sections 1–3) and the experiments it reports (Section 4) describe two different studies. Several headline numbers in the Abstract and Conclusion are not supported anywhere in the manuscript. These problems are fundamental. Fixing them will require either new experiments or a substantial rewrite of the paper's scope.

---

## 1. Summary of the submission

The authors propose a face super-resolution (FSR) framework. A generator conditioned on landmark heatmaps (FAN or YOLO-World) is trained with five losses: L1 pixel, non-saturating adversarial, ArcFace cosine identity, landmark heatmap, and a semi-cycled degradation-consistency loss. The Abstract and Introduction report up to 91.72% verification accuracy with FaceNet and 6.95 ms per image, with experiments on FFHQ, CelebA and SCFace.

Section 4, however, evaluates something else. It studies low-resolution face *recognition* on a self-collected dataset of 708 Asian identities. Five recognition pipelines are compared at 16×16 (raw pixels, an HR model tested directly, LR training from scratch, HR→LR fine-tuning, and HR→LR knowledge distillation). Results are reported on 80 held-out identities, and the KD pipeline is the best (67.3% linear-probe Top-1 against 64.8% for direct LR training and 63.4% for fine-tuning).

---

## 2. Strengths

1. **Identity-disjoint protocol.** Keeping the 80 evaluation identities out of backbone training is good practice and is clearly described.
2. **Informative baselines.** The raw-pixel floor, the 128×128 ceiling and the "HR model tested directly at LR" result frame the size of the resolution gap well (Table 2, Fig. 2).
3. **Analysis beyond the mean.** The per-identity distributions (Fig. 4), the country–gender breakdown (Fig. 5) and the pixel-memorisation diagnostics (Section 4.6) are welcome, and many papers in this area leave them out.
4. **Clear presentation of results.** Table 2 and Figs. 2–3 are easy to read, and the authors are candid that the training losses are not comparable across pipelines.

---

## 3. Major comments

### M1. The proposed method and the experiments do not match (critical)

Sections 1–3 describe an FSR generator *G_θ* that produces *Y_SR* and is trained with *L_total* (Eq. 1). Section 4 never evaluates this generator:

- The paper contains no super-resolved images and no SR metrics (PSNR, SSIM, LPIPS, NIQE, FID).
- No experiment uses FFHQ, CelebA or SCFace, although contribution 4 and the Introduction promise them.
- The method the experiments call "proposed" is **HR→LR knowledge distillation**. Section 3 never defines it: no KD loss, no student architecture, no teacher–student layer pairing, no temperature or weighting.
- There is no ablation of any of the five losses in Eq. 1, the paper's central technical claim.

The commented-out Highlights in the source (zero-leakage benchmark, 67.3% via distillation, 7 of 8 groups) describe the Section 4 study, not the method in Section 3. This suggests the manuscript merges two separate works.

**Requested:** Choose one scope. Either (a) evaluate the FSR framework of Section 3, with SR quality metrics, recognition on the SR outputs, comparisons with established FSR methods and loss ablations; or (b) rewrite the title, Abstract, Introduction, contributions and Section 3 so the paper is about HR→LR feature distillation for LR face recognition, with that method formally defined.

### M2. Headline numbers have no supporting evidence (critical)

| Claim | Where it appears | Supported in Section 4? |
|---|---|---|
| 91.72% verification accuracy (FaceNet) | Abstract; Contribution 4 | No |
| 92.85% verification accuracy (FaceNet) | Conclusion | No |
| 6.95 ms per image | Abstract; Contribution 4 | No |
| 6.80 ms per image / 147 FPS | Conclusion | No |
| LPIPS 0.098 | Conclusion | No |
| "Superior perceptual quality (LPIPS, NIQE)" | Abstract | No |
| "State-of-the-art" accuracy | Contribution 4; Conclusion | No comparison with other methods |

The Abstract and the Conclusion also disagree with each other (91.72% against 92.85%; 6.95 ms against 6.80 ms). Every quantitative claim must come from an experiment reported in the paper, with the hardware, batch size, input/output resolution and timing protocol stated. Claims without such support must be removed.

### M3. No comparison with prior work

All five pipelines in Table 2 are the authors' own variants. To support the claims, the paper needs comparisons with established methods on the same protocol:
- **LR face recognition:** for example cross-resolution distillation methods, and ArcFace/AdaFace-type backbones trained with resolution augmentation.
- **FSR followed by recognition:** if scope (a) is chosen, representative GAN-, transformer- and diffusion-based FSR methods (e.g. GFPGAN, CodeFormer, DiffBIR), with each SR output passed to the same recognition model.

Results on at least one public benchmark (e.g. SCFace, TinyFace or QMUL-SurvFace) are also needed so the work can be compared with the literature. A private dataset alone is not enough.

### M4. The method section is under-specified

Even for the FSR framework as written, the following are missing:
1. The **generator architecture** (backbone, depth, how *M_LM* is injected, upscaling factor) and the **discriminator architecture**. There is no architecture figure; Table 1 only lists the losses. The file `figures/fsr-identity-pipeline.png` is in the repository but is not used.
2. **How landmarks are obtained from 16×16 or 8×8 inputs.** FAN is unreliable at these sizes, and YOLO-World is an open-vocabulary *object detector*, not a 68-point heatmap regressor. Please explain how YOLO-World yields *K* = 68 Gaussian heatmaps, and report landmark accuracy at the input resolutions used.
3. **The semi-cycled loss.** How is *D_down* trained? With a learnable *D_down*, a trivial solution can satisfy *L_cycle* (e.g. *D_down* simply learns to undo *G_θ*). What prevents this? Where does the unpaired real-world LR data come from? The paper describes no real-world LR dataset.
4. **Hyperparameters.** λ₁…λ₅ are said to be set "based on empirical validation", but no validation procedure or sensitivity analysis is given.
5. **Training schedule.** Section 3.3 describes a two-stage schedule measured in iterations (50,000 iterations of pre-training), while Section 4.7 and Fig. 6 describe epoch-based training of recognition models (12/20/30 epochs). These cannot both describe the same model.

### M5. Statistical rigour of the recognition results

1. **Single runs only.** The gains are small: 2.5 pp for KD against direct LR in linear probe, and only **0.2 pp** in nearest-centroid accuracy (57.7 against 57.5). Please report the mean ± standard deviation over several seeds and/or several random 70/10/20 splits, and give confidence intervals or a paired significance test (e.g. McNemar's test on the 3,287 test images).
2. **Unequal training budgets.** KD and fine-tuning start from a teacher trained for 30 epochs, while direct LR is trained from scratch for 20. Please report results with matched compute, or explain the comparison.
3. **"Catastrophic forgetting" (finding 2).** A 1.4 pp gap from a single run does not establish forgetting. Either support the claim (e.g. by measuring HR accuracy after fine-tuning) or soften it.
4. **Per-identity statistics (Section 4.4)** are given as "approximately". Please report the exact values. The source contains a TODO comment that acknowledges this.
5. **Demographic analysis (Section 4.5).** With 10 identities per group, a claim such as "7 of 8 groups" needs uncertainty estimates. As written, it does not support the conclusion that the method "generalizes across demographic categories".

### M6. Dataset description, counts and ethics

1. **Identity counts do not add up.** The paper states 708 identities, but 609 backbone + 80 evaluation = 689. Nineteen identities are unaccounted for.
2. **Image counts do not add up.** The paper states 141,107 images, but 123,316 + 1,218 (backbone) + 11,491 + 1,640 + 3,287 (evaluation) = 140,952. A difference of 155 images is unexplained.
3. **Source, licence and consent.** The sample images in Fig. 1 look like public figures. Please state where the images come from, the licence or terms of use, whether consent was obtained, whether ethics-board approval was needed or obtained, and whether the dataset or its identity lists will be released.
4. **Curation details.** Please describe the face detection and alignment used for cropping, how duplicates and near-duplicates were removed, and the exact downsampling kernel used to make the 32/16/8 images. Bicubic-only degradation conflicts with the paper's stated focus on real-world degradation.
5. **Near-duplicates (Section 4.6).** 3.8% of test images have a pixel cosine similarity above 0.99 with a training image. Please report accuracy with these images removed.
6. **The term "zero leakage".** The linear probe and the centroids are fitted on 70% of the images of the *same* 80 evaluation identities. This is closed-set identification on identities unseen by the backbone, not open-set verification. Please state this precisely, and consider adding a 1:1 verification protocol (ROC, TAR@FAR) that matches the "verification" claims in the Abstract.

### M7. References

1. Of the 52 entries in the bibliography, **only 11 are cited** in the text. Many uncited entries are unrelated to the topic (tomato-trait super-resolution, QR-code restoration, ship detection, MRI, TDI-CCD circuits, gesture recognition, among others). Uncited references must be removed.
2. Many entries are incomplete: "and others" instead of full author lists, a publisher or university given as the venue (e.g. "MDPI / Nanjing Forestry University"), and no volume, pages or DOI.
3. All references are from 2026. The paper does not cite the foundational work it builds on: ArcFace, FaceNet, FAN, YOLO-World, CycleGAN, knowledge distillation (Hinton et al.), and established FSR and LR face recognition methods. These must be cited.
4. Some claims attributed to cited works (e.g. ">200 FPS" for [carraro2026yolo]) should be checked against the published versions.

---

## 4. Minor comments

1. **Target journal.** `\journal{Nuclear Physics B}` is a template placeholder. The repository also contains an unfilled Tech Science Press template (`TSP_template.tex`, with a stray `wwww` before `\section{Introduction}`). Please make sure the manuscript uses the template of the intended journal.
2. **Leftover TODO comments** in the source (Abstract, Section 3.3, Section 4.1, Section 4.4, Conclusion) must be resolved and removed before submission.
3. **Front matter.** List each author with their own `\author` command. Add a corresponding author (`\corref`/`\cortext`), an e-mail address (`\ead`) and ORCIDs. Enable the Highlights, which Elsevier journals usually require, and make them match the final scope.
4. **Required declarations.** Add a CRediT author statement, a Declaration of competing interest, a Data availability statement, Funding/Acknowledgements, and an Ethics statement (see M6.3).
5. **Table 1.** The caption mentions "five loss branches" while Section 3.1 mentions "four complementary loss modules". Please make them consistent.
6. **Percentage points.** "outperforms … by more than +35%" (Section 4.6) should say "35.3 percentage points".
7. **Number formatting in math mode.** `$50,000$` and `$3,287$` produce wrong spacing after the comma. Use `50{,}000`, text-mode numbers, or `siunitx`.
8. **`\resizebox` on Table 2** scales the font away from the body text size. A `tabular*` or `tabularx` at natural width is preferable.
9. **Compilation.** With `microtype` loaded, the document does not compile on systems without scalable versions of the default fonts (pdfTeX "auto expansion" error). Loading `lmodern` (or `\usepackage[T1]{fontenc}` with `lmodern`) solves this. There is also one overfull `\hbox` in the contributions list (source lines 172–173).
10. **Review version.** Please submit with the `review` option (double spacing) and `\linenumbers` so reviewers can refer to lines.
11. **Wording.** "Effectively eliminates identity drift", "rigorously preserving", "strictly constrained" and "state-of-the-art" are stronger than the evidence allows. Please tone these down.
12. **Fig. 6.** Accuracy curves are compared at different epoch counts (12 against 20). Please mark the comparison point clearly, or plot accuracy against compute or training images seen.
13. **Fig. 1.** If the images show identifiable people, please confirm that you have the right to publish them (see M6.3).
14. **Section 4 heading comment** ("UPDATED WITH 16x16 EVALUATION DATA") and similar internal notes should be removed.

---

## 5. Questions to the authors

1. Is the HR→LR KD model in Table 2 trained with any of the losses in Eq. 1? If so, which ones? If not, how does Section 4 relate to Section 3?
2. Where were the 91.72%/92.85% FaceNet verification results and the 6.80/6.95 ms timings obtained (dataset, protocol, hardware)?
3. What is the backbone architecture of the teacher and the student, and what is the dimension of the embedding used by the linear probe and the nearest-centroid classifier?
4. How does performance change at 8×8 and 32×32? These resolutions are generated (Section 4.1), but results are shown only for 16×16.
5. Will the code, trained models and dataset (or identity lists and download scripts) be made available?

---

## 6. Confidential comments to the editor

The manuscript in its current form contains quantitative claims in the Abstract and Conclusion (verification accuracy, latency, LPIPS) that no experiment in the paper supports. The two sections also disagree with each other. Together with a reference list that is mostly uncited and partly unrelated to the topic, this suggests the manuscript was assembled from different drafts and not checked before submission. I do not suspect misconduct, but the authors should be asked to give the source of every reported number. The dataset of identifiable faces also needs a clear statement of its source, licence and consent before the paper can be considered further.

The underlying recognition study (Section 4) is reasonably well designed. With proper scoping, baselines, statistics and a public benchmark, it could become a solid contribution.

---

*Reviewer 1*
