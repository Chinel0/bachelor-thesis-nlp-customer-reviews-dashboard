# Decision: Topic Modeling Method and Number of Topics

**Date:** 2026-11-03
**Status:** Decided — model and k selected. Full-dataset fit pending (see
`docs/results/step2_topics.md` once written).

## Decision

**NMF (Non-negative Matrix Factorization) with k=10 topics**, fit on
TF-IDF vectors of the lemmatized/cleaned review tokens (`clean_tokens`
from the Week 2 preprocessing pipeline), seed=42.

LDA (gensim) and BERTopic were both considered and ruled out. The final
model is fit on the **full** 203,934-review dataset; k-selection
(below) was done on a 20,000-review random sample (seed=42) for runtime
reasons — see Reasons.

## Reasons

- **LDA vs. NMF — coherence sweep (c_v, k=5 to 20, 20,000-review
  sample, seed=42).** Results in
  `data/processed/topic_coherence_sweep.csv`, plotted in
  `figures/topic_coherence_sweep.png`. LDA's coherence curve is noisy
  and non-monotonic (peak at k=6: 0.625; trough at k=15: 0.518, with no
  stable trend in between). NMF's curve is smooth and rises to a
  plateau around k=9–11 (0.576 at k=9, 0.571 at k=10, 0.573 at k=11),
  staying in a stable 0.56–0.58 band through k=20. A smooth, stable
  curve is more trustworthy for picking k than a noisy one, and is
  consistent with NMF's deterministic optimization (vs. LDA's
  stochastic variational inference) being more suitable for a dataset
  of short, informal reviews.
- **Qualitative top-words check.** Comparing the actual top-10-word
  lists side by side (not just the coherence number), NMF's topics were
  more cleanly separated and interpretable than LDA's at comparable k
  — LDA repeatedly mixed language artifacts (e.g. Spanish stopwords)
  and generic sentiment words into otherwise topical clusters, where
  NMF kept them more separated. This matches the literature cited in
  Chapter 2 on NMF's tendency to produce sparser, more interpretable
  components on short-text corpora.
- **BERTopic.** Considered as a third option (uses sentence embeddings
  + HDBSCAN clustering rather than a bag-of-words factorization) but
  not run to completion this round — installing its dependency chain
  (umap-learn → tensorflow) required a TensorFlow upgrade
  (2.17.0 → 2.21.0) to resolve a NumPy 2.x incompatibility, and a timing
  benchmark was deferred in favor of finishing the LDA/NMF comparison
  first, given the Nov 2 schedule target. Left as a documented
  possible extension, not pursued further for the submitted thesis
  unless time allows a revisit.
- **Why k=10 over k=9 (NMF's raw coherence-maximizing k).** Coherence
  at k=9 (0.576) and k=10 (0.571) are close enough that coherence alone
  doesn't decide it. Inspecting the actual top-word lists: at k=9, the
  clearly negative/complaint cluster ("not, buy, expect, money, waste,
  worth...") is blended together with a general "fit/size" cluster. At
  k=10, that negative/complaint cluster separates out cleanly as its
  own topic. Since one of this thesis's own RQs is about sentiment and
  complaint patterns, having a clean negative topic is methodologically
  more useful than a marginally higher coherence score — k=10 was
  chosen for this interpretability reason.

## Final Topic Names (NMF, k=10)

Topics were labeled manually by the thesis author from each topic's
top-10 TF-IDF words — this is a standard, documented step in topic
modeling methodology (a model clusters co-occurring words but does not
itself produce a thematic label; see Chapter 2 literature review on
human-in-the-loop topic interpretation).

| ID | Top words | Name |
|---|---|---|
| 0 | hair, soft, thick, use, brush, hold, long, easy, dry, feel | Hair Texture & Feel |
| 1 | love, daughter, color, absolutely, buy, soft, granddaughter, order, stuff, headband | Gift Purchases |
| 2 | great, price, quality, value, buy, color, look, smell, hold, fit | Feeling / Satisfaction |
| 3 | good, quality, price, value, look, far, buy, smell, pretty, brush | Product Value |
| 4 | like, wig, look, color, picture, wear, beautiful, natural, feel, exactly | Wig Appearance & Natural Look |
| 5 | product, use, excellent, smell, recommend, shampoo, conditioner, like, time, dry | Shampoo/Conditioner Routine & Scent |
| 6 | work, use, easy, perfectly, fine, need, brush, long, daughter, little | Ease of Use & Functionality |
| 7 | nice, quality, color, soft, price, pretty, little, easy, head, texture | Overall Quality & Texture |
| 8 | cute, perfect, super, headband, head, daughter, fit, wear, comfortable, easy | Headband Fit & Comfort |
| 9 | not, buy, expect, money, head, worth, small, waste, break, return | Complaints & Regret |

Note: Topics 2, 3, and 7 overlap considerably (quality/price/value
language). This is flagged as a known soft boundary rather than a
clean separation — reviews near the boundary of these three may be
assigned somewhat arbitrarily by the model. This is reported as a
limitation rather than resolved by merging, since merging would have
reduced interpretability elsewhere (see k=9 vs. k=10 reasoning above).

## Documented Limitation: Non-English Reviews

Full-dataset language detection (`langdetect`, seed=42, results in
`data/processed/language_detection.csv`) initially flagged 13,427
reviews (6.58%) as non-English. Spot-checking the actual text behind
each flagged language found that this raw figure is dominated by
`langdetect` misclassifying short English phrases — `ro`, `af`, `so`,
`ca`, `no`, `sl`, and `cy` were all confirmed false positives on
inspection. Only `es` (Spanish, 2,797 reviews, **1.37%** of the
dataset) was a genuine finding. This is documented as a limitation of
the topic model rather than corrected for: non-English review text
contributes noise to the English-trained TF-IDF vocabulary (visible as
Spanish stopwords surfacing in some LDA topics during the comparison
above), but at 1.37% of the dataset it was judged too small to justify
a separate language-filtering step, which would add complexity and its
own risk of incorrectly dropping valid English reviews (given
`langdetect`'s demonstrated unreliability on short text).
