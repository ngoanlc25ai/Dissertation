# Response to Reviewer 1 — Round 5

We thank the reviewer for recommending acceptance and for checking the repository history. The remaining points are addressed as follows.

## Limitations
- Limitation (vi) now reads: "Most results are reported at 16×16; at 8×8 we ran only the 2×2 design, and we did not test 32×32." It no longer contradicts Section 5.4.
- The two limitations numbered (ix) are now (ix) and (x).

## Wording on the 67 identities
- **Effect of the longer schedule.** "Most of the deficit of fine-tuning comes from its schedule" now reads "About half". The longer schedule recovers 1.5 of the 3.1-point deficit; the remaining 1.5 points are not significant. Section 5.3, Section 6.2 and the Conclusion use the same wording.
- **Asymmetry of the target effect.** Section 5.3 adds a sentence on why the target adds 4.0 points from the teacher but 2.5 points from random initialisation. Teacher-initialised fine-tuning is 1.5 points below the scratch model, while the two distillation students are equal.

## Ethics
The committee's decision is still pending. The `[AUTHOR CHECK]` marker remains in the Ethics statement until we can state the decision, its reference number and the data-protection basis. We will then remove the marker and set `\showauthorchecksfalse` before submission.

## Minor points
- **Holm families.** The sensitivity paragraph (Section 5.9) now says that its adjustment is within the 29 tests that exist on all three evaluation sets. This differs from the 33-test family used in the tables, which includes the 8×8 tests that exist only on 67 identities.
- **Near-duplicates (Section 5.8)** are recomputed on the 67 identities (2,752 test images):
  - 3.8% (104 images) have a nearest neighbour above 0.99 and 7.5% above 0.95;
  - every nearest neighbour above 0.99 belongs to the same identity;
  - the pixel 1-NN classifier reaches 34.4%, against 33.5% for the raw-pixel logistic regression.

  The paragraph on the two cross-identity photographs now says that it refers to all 80 identities, before the exclusion rule.
- **Template.** `cas-common.sty` is restored to the unmodified file distributed with the template. The missing space between author names on the highlights page is therefore back; Elsevier's production class will typeset that page.
