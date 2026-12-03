# Response to Reviewer 1 — Round 1

**Manuscript:** Cross-Resolution Feature Distillation for Identity-Preserving Face Recognition at 16×16 Pixels
*(previous title: Identity-Preserving Face Super-Resolution via Multi-Prior Landmark Guidance and ArcFace Embedding)*
**Revised source:** `PhD_Dissertation/elsarticle-template-num.tex`

> **Status of this draft.** This response was prepared together with the text revision. Items marked
> **[AUTHOR ACTION]** need new experiments or information that only the authors have. The manuscript marks the
> matching places in red as `[AUTHOR CHECK: …]`. Every one of them must be resolved, and this letter updated,
> before resubmission.

We thank the reviewer for a careful and constructive report. We agree with the main criticism: the previous version merged the description of a face super-resolution framework with a recognition study that did not evaluate it. Following option (b) of comment M1, we have rewritten the paper as a study of HR-to-LR feature distillation for low-resolution face recognition. That is the study our experiments actually support. Below, reviewer comments are quoted in italics and followed by our response and the changes made.

---

## Major comments

### M1. The proposed method and the experiments do not match

*Choose one scope… or (b) rewrite the title, Abstract, Introduction, contributions and Section 3 so the paper is about HR→LR feature distillation for LR face recognition, with that method formally defined.*

**Response.** We chose option (b).
- The title, Abstract, Highlights, keywords, Introduction and contributions now describe the recognition study.
- The super-resolution generator, its five losses and the landmark/cycle components were removed from the Method section. Super-resolution and restoration are now discussed only as related work (Section 2.3), as an alternative family of approaches.
- The new Section 3 formally defines the HR teacher (ArcFace loss, Eq. 1), the distillation objective (Eqs. 2–3), the five compared pipelines (new Table 1) and the evaluation protocol (Section 3.5).
- The FFHQ/CelebA/SCFace claims were removed, because no experiment used these datasets.

**[AUTHOR ACTION]** Confirm the exact distillation setting so the formulation matches the code: backbone, embedding dimension *d*, ArcFace *s* and *m*, the form of the distillation loss (cosine on final embeddings vs. MSE or intermediate features), its weight β, and how the 16×16 input enters the network.

### M2. Headline numbers have no supporting evidence

**Response.** We agree. All unsupported figures were removed: 91.72% and 92.85% FaceNet verification, 6.95 ms, 6.80 ms/147 FPS, LPIPS 0.098, "superior perceptual quality" and "state-of-the-art". Every number in the Abstract, Highlights and Conclusion now comes from Table 3 or Section 5. These numbers are 80.2%, 45.4%, 67.3%, 64.8%, 63.4%, 32.0%, and 7 of 8 groups. The Abstract also states that the results come from single runs.

### M3. No comparison with prior work

**Response.** We added the relevant literature on cross-resolution distillation (Ge et al., Massoli et al., Shin et al.), quality-adaptive training (AdaFace), restoration (GFPGAN, CodeFormer) and LR benchmarks (SCface, TinyFace, QMUL-SurvFace) in Section 2. The missing comparisons are stated explicitly as a limitation in Section 5.6.

**[AUTHOR ACTION]** The reviewer asks for (i) at least one published cross-resolution baseline under our protocol, (ii) a restoration-then-recognition baseline (e.g. GFPGAN or CodeFormer outputs fed to the HR teacher), and (iii) results on at least one public benchmark (e.g. TinyFace or SCface). The repository already contains CodeFormer/GFPGAN notebooks. These could provide baseline (ii) if the restored 16×16 → 128×128 outputs are passed through the teacher and evaluated with the same classifiers.

### M4. The method section is under-specified

**Response.**
- M4.1–M4.3 (generator, discriminator, landmarks from 16×16 inputs, YOLO-World heatmaps, the *D_down* trivial solution, the source of real-world LR data) applied to the super-resolution framework. That framework is no longer part of the paper, so these points no longer apply.
- M4.4: the λ weights were removed together with the SR losses. The remaining hyperparameter β will be reported with its selection procedure.
- M4.5: the inconsistent 50,000-iteration schedule was removed. Section 4.3 now gives the epoch-based schedule actually used (30/20/12 epochs), which matches Fig. 6.

**[AUTHOR ACTION]** Fill in optimizer, learning-rate schedule, batch size, augmentation, hardware and software (Section 4.3), and how β was chosen.

### M5. Statistical rigour

**Response.**
- M5.1: We now state clearly (Abstract, Sections 4.3, 5.1 and 5.6) that all results come from single runs. We also point out that the nearest-centroid gain of distillation over training from scratch is only 0.2 points.
- M5.2: Section 5.5 and the Fig. 6 caption now state that the comparison is not compute-matched. They say what the curves do and do not show.
- M5.3: "Catastrophic forgetting" was removed. Finding 2 is now phrased as a hypothesis, and we explicitly say that it was not tested.
- M5.4: The approximate per-identity statistics are marked for replacement with exact values.
- M5.5: The demographic claim was softened. Section 5.3 notes that each group has only 10 identities and that the breakdown does not support a general claim about demographic generalisation.

**[AUTHOR ACTION]**
1. Repeat the three adapted pipelines over ≥3 seeds (or ≥3 random 70/10/20 splits) and report mean ± std.
2. Run McNemar's test on the 3,287 paired test predictions (distillation vs. each baseline).
3. Give exact per-identity medians and quartiles.
4. Optionally, add bootstrap confidence intervals over identities for Fig. 5.
5. Optionally, add a compute-matched baseline (e.g. direct LR for 42 epochs, or the teacher's 30 + 12).

### M6. Dataset description, counts and ethics

**Response.**
- A new Table 2 gives identities and images per country and gender; the totals are 708 identities and 141,107 images.
- The text no longer says the dataset is free of demographic bias. It now states that the dataset is imbalanced: Japanese females have 58 identities and Korean males 60, against 96–100 in the other groups.
- "Zero leakage" was replaced by "identity-disjoint". Section 3.5 now explains that the protocol is closed-set identification on identities the backbone has not seen, not open-set verification, and the paper no longer makes verification claims (M6.6).
- Section 4.1 states that the LR images are synthetic and do not cover real-world degradations (M6.4).
- An Ethics statement and a Data availability section were added (M6.3).

**[AUTHOR ACTION]**
1. Explain the 19 identities and 155 images that are in neither split (M6.1, M6.2).
2. Give the image source, licence/terms, consent and ethics-approval status, and whether data or identity lists will be released (M6.3).
3. Describe the face detector/aligner, de-duplication and the exact downsampling kernel (M6.4).
4. Report accuracy with the 3.8% near-duplicate test images removed (M6.5).
5. Confirm the right to publish the faces in Fig. 1, or replace it with consented or blurred examples (M6.3, minor 13).
6. Optionally, add a 1:1 verification protocol (ROC, TAR@FAR) (M6.6).

### M7. References

**Response.**
- The reference list was reduced from 52 to 27 entries, and every remaining entry is cited. The off-topic entries (tomato traits, QR codes, ships, MRI, TDI-CCD, gestures, etc.) were removed.
- We added the foundational references the reviewer listed: ArcFace, FaceNet, FAN, YOLO-World, CycleGAN, and Hinton et al. on knowledge distillation. We also added FitNets, AdaFace, FSRNet, Super-FAN, GFPGAN, CodeFormer, the three cross-resolution distillation papers, and the SCface, TinyFace and QMUL-SurvFace benchmarks.
- The unverified ">200 FPS" claim attributed to Carraro et al. was removed.

**[AUTHOR ACTION]** Complete the 2026 entries marked in red (journal, volume, article number, DOI), and verify them against the published versions (M7.2, M7.4). Double-check all DOIs and page ranges of the added references.

---

## Minor comments

| # | Comment | Change |
|---|---|---|
| 1 | Target journal | `\journal{}` placeholder changed to "[target journal]". **[AUTHOR ACTION]** Set the real journal name. The TSP template is not used for this submission. |
| 2 | Leftover TODOs | All old TODO comments were removed. Open items are now explicit `[AUTHOR CHECK]` markers. Setting `\showauthorchecksfalse` makes the compilation fail while any marker remains. |
| 3 | Front matter | Each author now has a separate `\author`. `\corref`/`\cortext` and `\ead` were added, and the Highlights are enabled and match the new scope. **[AUTHOR ACTION]** Add the real e-mail and the ORCIDs. |
| 4 | Declarations | CRediT, competing interests, data availability, ethics, funding and acknowledgements sections were added. **[AUTHOR ACTION]** Fill in their content. |
| 5 | "Five" vs "four" loss branches | Resolved by removing the SR loss table. |
| 6 | "+35%" | Now "35.3 percentage points". |
| 7 | Numbers in math mode | `$50,000$` was removed, and numbers are now written in text mode or as `141{,}107`. |
| 8 | `\resizebox` on the results table | Removed. The table now uses natural width at `\small`. |
| 9 | Compilation / overfull box | `fontenc` (T1) and `lmodern` were added. The overfull contribution line is gone; two overfull boxes under 3 pt remain. |
| 10 | Review version | `review` class option and `\linenumbers` enabled. |
| 11 | Over-strong wording | Phrases such as "eliminates identity drift", "rigorously", "strictly" and "state-of-the-art" were removed. |
| 12 | Fig. 6 comparison point | The caption now says the curves should be compared at equal epochs (e.g. epoch 12), and Section 5.5 explains that the comparison is not compute-matched. **[AUTHOR ACTION, optional]** Add a vertical marker at epoch 12 in the figure. |
| 13 | Fig. 1 identifiable people | See M6.3. |
| 14 | Internal notes | Removed. |

---

## Questions to the authors

1. *Is the KD model trained with any of the losses in Eq. 1?* No. The super-resolution framework of the previous Section 3 was not used in the reported experiments, and it has been removed. The distillation student is trained with Eq. 3 of the revised manuscript. **[AUTHOR ACTION]** Confirm.
2. *Source of the 91.72%/92.85% and 6.80/6.95 ms figures?* These figures do not come from any experiment reported in the paper and have been removed.
3. *Backbone and embedding dimension?* **[AUTHOR ACTION]** Section 3.2 / 3.1.
4. *Results at 8×8 and 32×32?* Not yet available; listed as a limitation. **[AUTHOR ACTION]** Add them if possible.
5. *Release of code, models and data?* **[AUTHOR ACTION]** Data availability statement.
