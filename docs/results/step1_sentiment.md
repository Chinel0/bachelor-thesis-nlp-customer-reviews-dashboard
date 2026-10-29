# Step 1 Results — Sentiment Validation

All numbers below are copied directly from executed notebook cells in
`Customer_Review.ipynb` (verified via full `nbconvert --execute`), not
estimated. Figures referenced are saved under `figures/`.

## 1a. Ground-Truth Labeling Sample

Stratified random sample, 40 reviews per star rating (1-5), seed=42,
200 reviews total. Labeling file contained only `review_id` and
`text` — no star rating, no model prediction — to avoid anchoring the
label to the rating, then shuffled so the original rating group
couldn't be inferred from row order. All 200 reviews were manually
labeled (positive/neutral/negative) by the thesis author.

Label distribution produced by the author: negative=86, positive=66,
neutral=48.

## 1b. RoBERTa vs. nlptown vs. Human Labels (main evidence for RQ1)

Scored against the 200 human labels:

| Signal | Accuracy | Macro F1 |
|---|---|---|
| nlptown | 0.830 | 0.802 |
| Star rating (mapped 1-2=neg, 3=neu, 4-5=pos) | 0.760 | 0.722 |
| **RoBERTa (main model)** | **0.655** | **0.643** |

RoBERTa per-class (precision / recall / F1):
- negative: 0.955 / 0.488 / 0.646
- neutral: 0.403 / 0.604 / 0.483
- positive: 0.714 / 0.909 / 0.800

RoBERTa confusion matrix (rows=true, cols=predicted; order
negative/neutral/positive):
```
[[42 37  7]
 [ 2 29 17]
 [ 0  6 60]]
```

nlptown per-class (precision / recall / F1):
- negative: 0.926 / 0.872 / 0.898
- neutral: 0.737 / 0.583 / 0.651
- positive: 0.778 / 0.955 / 0.857

nlptown confusion matrix:
```
[[75  9  2]
 [ 4 28 16]
 [ 2  1 63]]
```

Star rating (mapped) per-class (precision / recall / F1):
- negative: 0.863 / 0.802 / 0.831
- neutral: 0.550 / 0.458 / 0.500
- positive: 0.762 / 0.924 / 0.836

Star rating confusion matrix:
```
[[69 14  3]
 [10 22 16]
 [ 1  4 61]]
```

**Interpretation for Chapter 4**: RoBERTa is the least accurate of the
three signals against independent human judgment — notably, even the
raw star rating outperforms it. RoBERTa's weak point is recall on
negative reviews (48.8%): it defaults to "neutral" rather than
committing to "negative" in 37 of 86 truly-negative cases. This is a
genuine accuracy/independence tradeoff, not a pipeline flaw: nlptown's
higher accuracy plausibly reflects rating-correlated training signal
(it was trained on product reviews using star ratings as labels),
which is exactly the circularity RoBERTa's independence is needed to
avoid for the RQ3 rating-mismatch analysis below. State this tension
explicitly rather than treating RoBERTa's lower raw accuracy as a
weakness to hide.

## 1c. Rating vs. Text Sentiment Mismatch, Full Dataset (feeds RQ3)

Computed on all 203,934 reviews (RoBERTa predictions):

- 4-5 star reviews: 141,134 total; 1,420 (1.01%) predicted negative.
- 1-2 star reviews: 45,227 total; 2,115 (4.68%) predicted positive.

The mismatch rate is notably larger in the 1-2 star direction.
Concrete examples (full set in `Customer_Review.ipynb`, Step 1c
section) include genuine rating anomalies in the source data (a
5-star review reading "worst lace closure ever!!!"; a 1-star review
reading "...hair is becoming healthier and happier!") as well as one
clear model limitation: a 1-star review describing a choking-hazard
incident scored positive because it contains almost no explicit
negative vocabulary, and the model cannot infer real-world severity
from descriptive language alone — stated directly as a limitation,
not something further tuning would fix.

## 1d. 512-Token Truncation

236 of 203,934 reviews (0.12%) exceed 512 subword tokens; max length
2,132. Per the task instruction, this share is small enough to
document as a limitation rather than requiring a head+tail truncation
strategy — default keep-first-512 truncation is used throughout.

## 1e. Sentiment Distribution Plots

Figures: `figures/sentiment_overall.png`, `figures/sentiment_by_rating.png`,
`figures/sentiment_by_subcategory.png`, `figures/sentiment_over_time.png`.

- **Overall**: 61.0% positive (124,458), 25.2% neutral (51,321), 13.8%
  negative (28,155).
- **By star rating**: clean monotonic relationship — 1-star reviews
  57.6% negative / 3.1% positive; 5-star reviews 87.4% positive / 0.6%
  negative.
- **By sub-category**: wigs/extensions ("unit") has the highest
  negative share (18.3%) and lowest positive share (56.5%) of any
  sub-category; accessories have the lowest negative share (10.6%).
  Consistent with wigs/extensions being complex, higher-expectation
  products (fit, shedding, quality variance) with more that can go
  wrong relative to simpler products.
- **Over time** (2010+; earlier years have too few reviews to be
  meaningful): positive share was fairly stable at ~65-69% from
  2014-2019, then declined to 51.7-56.3% in 2021-2023, with negative
  and neutral share both rising correspondingly. Flagged as a pattern
  worth noting, not over-interpreted as to cause from this data alone.

## Code Cleanup

Docstrings added to previously undocumented pipeline functions:
`build_pattern`, `assign_categories`, `top_group` (product filtering),
`map_rating`, `map_nlptown` (Step 1b sentiment-scale mapping).
