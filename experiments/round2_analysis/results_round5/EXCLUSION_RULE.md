# Evaluation set of the round-5 revision: exclusion rule

Fixed on 2026-12-18, before any accuracy, test or figure on the reduced set was computed,
and agreed with Reviewer 1 (round 4, item C1 and follow-up). The 8x8 experiment uses the same set.

An evaluation image is excluded if any of the following holds:

1. **Flagged identity.** Its identity is flagged by the identity-level check of notebook section 6b
   with the HR teacher of run 3, of the seed-43 run *or* of the seed-44 run (union over the three
   teachers). The check compares the identity's HR-teacher centroid (at most 20 images) with the
   centroid of every backbone identity and flags it when some backbone identity is more similar than
   the evaluation identity's most similar other evaluation identity.
2. **Near-duplicate of a backbone image.** Its mean-centred 16x16 pixel cosine to some backbone
   image exceeds 0.99.
3. **Within-evaluation duplicate.** It is one of the four images of the two duplicated photographs
   found in round 4 (img 62200, 65731, 65633, 62268).

Outcome (counts only): 13 identities flagged (5 by all three teachers, 5 by two, 3 by one);
67 of the 80 evaluation identities remain, with 2,752 test images. Identities per country-gender
group: 10, 10, 7, 6, 9, 10, 6, 9. Flagged identities are excluded because they may be the same person
as a backbone identity or very similar to one; only two are known to be the same person.

`excluded_img_ids_67.txt` lists the excluded image ids (2676 ids). Identity names are
not published.
