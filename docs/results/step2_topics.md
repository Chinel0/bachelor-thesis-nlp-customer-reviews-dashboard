# Step 2 Results — Topic Modeling

All numbers below are copied directly from executed notebook cells in
`Customer_Review.ipynb` (verified via full `nbconvert --execute`), not
estimated. Model choice and topic names are documented in
`docs/decisions/topic_model.md`. Figures referenced are saved under
`figures/`.

## 2a. Model Fit (NMF, k=10, full dataset)

203,454 of 204,013 reviews (99.73%) have at least one token after Week
2 preprocessing and were used to fit the model; 559 (0.27%) have empty
`clean_tokens` and are excluded from topic modeling entirely. TF-IDF
matrix: 203,454 docs × 10,092 terms. NMF fit (seed=42) completed in
17.7s on the full dataset.

K-selection used a 20,000-review sample (seed=42) for runtime reasons
— see `data/processed/topic_coherence_sweep.csv` and
`figures/topic_coherence_sweep.png` for the full LDA-vs-NMF, k=5-20
coherence sweep behind that decision.

**Caught during verification**: NMF's topic ordering is not stable
across different corpus sizes, even with a fixed seed. The topic names
assigned from the 20,000-review sample did not line up with the same
topic IDs once the model was refit on the full 203,454-review corpus —
topics 4, 5, 6, and 9 had shifted. This was caught by comparing each
topic's actual top words against the named list before trusting any
downstream numbers, and the mapping was corrected before computing
topic sizes or the sentiment join below.

## 2b. Topic Sizes (full dataset)

| Topic | Reviews | Share |
|---|---|---|
| Complaints & Regret | 42,331 | 20.8% |
| Hair Texture & Feel | 32,741 | 16.1% |
| Wig Appearance & Natural Look | 21,015 | 10.3% |
| Shampoo/Conditioner Routine & Scent | 19,584 | 9.6% |
| Gift Purchases | 19,050 | 9.4% |
| Feeling / Satisfaction | 15,354 | 7.5% |
| Headband Fit & Comfort | 15,108 | 7.4% |
| Product Value | 15,091 | 7.4% |
| Ease of Use & Functionality | 12,954 | 6.4% |
| Overall Quality & Texture | 10,226 | 5.0% |

**Complaints & Regret is the single largest topic** (20.8% of all
reviews) — larger than any clearly positive topic, including the two
most hair-product-specific topics (Hair Texture & Feel, Wig
Appearance). Complaint language is the most common dominant theme in
this dataset's topic space, not a small niche.

## 2c. Topic × Sentiment (joins topic model with RoBERTa sentiment, RQ2)

| Topic | Negative | Neutral | Positive |
|---|---|---|---|
| Gift Purchases | 1.0% | 1.5% | 97.5% |
| Feeling / Satisfaction | 2.2% | 5.0% | 92.8% |
| Overall Quality & Texture | 4.5% | 13.8% | 81.7% |
| Headband Fit & Comfort | 4.3% | 22.6% | 73.1% |
| Product Value | 8.2% | 15.2% | 76.6% |
| Shampoo/Conditioner Routine & Scent | 13.7% | 16.9% | 69.4% |
| Ease of Use & Functionality | 10.5% | 23.5% | 65.9% |
| Hair Texture & Feel | 13.1% | 36.0% | 50.9% |
| Wig Appearance & Natural Look | 16.1% | 29.7% | 54.2% |
| Complaints & Regret | 32.0% | 43.4% | 24.6% |

**Complaints & Regret has the lowest positive share (24.6%) and
highest negative share (32.0%) of any topic by a wide margin** —
directly consistent with its name and top words, and a useful
cross-check that the topic assignment reflects something real rather
than an artifact of the factorization. **Wig Appearance & Natural
Look** is the next most negative-leaning topic (54.2% positive, 16.1%
negative), consistent with the Step 1e finding that the
wigs/extensions sub-category had the highest negative sentiment share
of any sub-category (18.3% — see `docs/results/step1_sentiment.md`).
Gift Purchases and Feeling/Satisfaction are overwhelmingly positive
(97.5% and 92.8%), as expected for reviews centered on gift-giving or
general satisfaction rather than a specific product attribute.

Figure: `figures/sentiment_by_topic.png`.

Interim data file: `data/processed/reviews_topics.csv` (row_id,
topic_id, topic_name — 203,454 rows) — intended for reuse in Step 4/5
(dashboard star schema) and Step 3 (suspicious review detection may use
topic as a feature).

## 2d. Language Detection, Full Dataset (limitation check)

Full dataset (204,013 reviews), `langdetect` seed=42, 20.1 minutes:

| Language | Count | Share |
|---|---|---|
| English (en) | 189,822 | 93.05% |
| Spanish (es) | 2,797 | 1.37% |
| Romanian (ro) | 1,979 | 0.97% |
| Afrikaans (af) | 1,417 | 0.69% |
| Somali (so) | 932 | 0.46% |
| (too short to detect) | 764 | 0.37% |
| Catalan (ca) | 691 | 0.34% |
| French (fr) | 644 | 0.32% |
| Norwegian (no) | 545 | 0.27% |
| Slovenian (sl) | 539 | 0.26% |

Raw non-English share (excluding too-short): 13,427 (6.58%).
Spot-checking the actual text behind each flagged language found that
only **Spanish (1.37%) is a genuine finding** — `ro`, `af`, `so`, `ca`,
`no`, `sl` are all confirmed false positives from `langdetect`
misclassifying short English phrases. Numerically consistent with the
earlier standalone check (93.08% en / 1.37% es), confirming this step
is reproducible inside the notebook. Documented as a limitation of the
topic model rather than filtered out — see
`docs/decisions/topic_model.md`.
