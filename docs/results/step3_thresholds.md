# Step 3: Threshold Rule and Results at 1%, 3% and 5%

Answers the supervisor's request to define how the anomaly threshold is selected and to show how different thresholds affect the findings. Numbers come from the notebook section "STEP 6, supervisor feedback", cell "thresholds" (Isolation Forest with 200 trees, seed 42, the nine standardized features, 204,013 reviews).

Terminology: reviews flagged by the Isolation Forest are "suspicious". The model finds statistical anomalies and does not confirm fraud.

## 1. What the threshold is

The Isolation Forest gives every review an anomaly score (`decision_function`, lower means more anomalous). The parameter `contamination` is the share of reviews that is flagged: the flagged reviews are the ones with the lowest scores. The flagged share is therefore set by the parameter, not discovered from the data.

| Contamination | Reviews flagged | Highest score among flagged | Lowest score among not flagged |
|---|---|---|---|
| 0.5% | 1,021 (0.50%) | -0.0000 | 0.0000 |
| 1% | 2,041 (1.00%) | -0.0000 | 0.0000 |
| 2% | 4,081 (2.00%) | -0.0000 | 0.0000 |
| 3% | 6,121 (3.00%) | -0.0000 | 0.0000 |
| 5% | 10,201 (5.00%) | -0.0000 | 0.0000 |

The seed-42 flags at 1% are identical to the saved file `data/processed/suspicious_review_flags.csv`: True.

## 2. The rule that was used, and a test of it

**Rule as recorded** (`docs/decisions/suspicious_review_detection.md`, 2026-11-03): compute, for the candidate levels 1%, 3% and 5%, the enrichment of the flagged set for four patterns (unverified purchase, near-duplicate text, product burst, user burst), and choose the level with the highest enrichment. Enrichment = share of flagged reviews with the pattern divided by the share in all reviews.

**Result of that rule:** for the three candidates the enrichment is highest at 1% for all four patterns (table below), so 1% was chosen. An earlier working value of 0.03 was replaced.

**Test of the rule.** Two more levels (0.5% and 2%) were added, with the same model and seed.

| Contamination | Flagged | unverified purchase | near-duplicate text (Jaccard at least 0.8) | product burst (5+ reviews, same product, same day) | user burst (3+ reviews, same user, same day) | reviewer has more than one review | rating-sentiment mismatch | 5 or more helpful votes |
|---|---|---|---|---|---|---|---|---|
| 0.5% | 1,021 | 8.4x | 80.3x | 13.4x | 82.0x | 7.5x | 11.2x | 6.3x |
| 1% | 2,041 | 7.9x | 49.6x | 14.9x | 58.6x | 6.8x | 10.6x | 5.8x |
| 2% | 4,081 | 7.3x | 28.6x | 16.7x | 47.4x | 6.2x | 10.2x | 4.8x |
| 3% | 6,121 | 6.6x | 20.8x | 14.6x | 33.3x | 5.8x | 10.1x | 4.6x |
| 5% | 10,201 | 5.6x | 14.0x | 11.6x | 20.0x | 5.3x | 11.0x | 4.1x |
| Share of all reviews | 204,013 | 8.072% | 0.057% | 0.518% | 0.170% | 9.995% | 1.733% | 4.415% |

Facts from the table:
- The flagged sets are nested: every review flagged at a smaller level is also flagged at every larger level (checked for 0.5% in 1%, 1% in 2%, 2% in 3%, 3% in 5%: True, True, True, True). From 1% to 3% 4,080 reviews are added, from 3% to 5% 4,080.
- With 0.5% as a candidate, the highest enrichment would be at 0.5% for unverified purchase (8.4x), near-duplicate text (80.3x) and user burst (82.0x). For product burst the highest value is at 2% (16.7x), not at the smallest level (13.4x at 0.5%, 14.9x at 1%, 14.6x at 3%, 11.6x at 5%).
- Rating-sentiment mismatch (not one of the original four) is not monotone: 0.5% 11.2x, 1% 10.6x, 2% 10.2x, 3% 10.1x, 5% 11.0x.

**Limits of the rule:**
1. All four patterns are derived from input features of the model (`verified_purchase`, `max_jaccard_same_product`, `product_day_burst_count`, `user_day_burst_count`), so enrichment is not independent validation.
2. Because the sets are nested, the smaller set is always the more extreme part of the larger set. For patterns that the score ranks well, enrichment therefore tends to fall as contamination rises. The rule does not identify an optimum; with a smaller candidate it would have chosen a smaller value for three of the four patterns.
3. It does not use any labeled data. The manual check (`docs/results/step3_manual_check.md`) is the only labeled comparison.

**Proposed rule for the thesis (for the author to adopt or reject):** describe 1% as a review budget chosen for manual follow-up (about 2,041 reviews, one in a hundred), not as an optimum; report 3% and 5% as sensitivity levels; call the enrichment table a descriptive check, not a selection criterion; and state the history honestly (a working value of 0.03 was used first and replaced by 0.01 once the enrichment table existed).

## 3. How the flagged reviews differ at each threshold

Mean of each model feature for flagged and not flagged reviews (seed 42):

| Feature | All reviews | 1% flagged | 1% not flagged | 3% flagged | 3% not flagged | 5% flagged | 5% not flagged |
|---|---|---|---|---|---|---|---|
| `verified_purchase` | 0.919 | 0.361 | 0.925 | 0.464 | 0.933 | 0.551 | 0.939 |
| `max_jaccard_same_product` | 0.108 | 0.168 | 0.107 | 0.157 | 0.106 | 0.150 | 0.106 |
| `product_day_burst_count` | 1.15 | 1.82 | 1.14 | 1.81 | 1.13 | 1.70 | 1.12 |
| `reviews_by_user` | 1.29 | 12.57 | 1.18 | 6.79 | 1.12 | 4.85 | 1.11 |
| `user_day_burst_count` | 1.02 | 1.55 | 1.02 | 1.37 | 1.01 | 1.33 | 1.00 |
| `review_length` | 31.87 | 125.15 | 30.93 | 98.70 | 29.80 | 83.64 | 29.15 |
| `helpful_vote` | 0.94 | 9.29 | 0.86 | 6.65 | 0.76 | 5.51 | 0.70 |
| `rating_sentiment_mismatch` | 0.017 | 0.183 | 0.016 | 0.174 | 0.012 | 0.190 | 0.008 |
| `abs_rating_deviation` | 0.906 | 1.084 | 0.904 | 1.105 | 0.899 | 1.094 | 0.896 |

Share of flagged reviews that show each signal:

| Signal | All reviews | Flagged at 1% | Flagged at 3% | Flagged at 5% |
|---|---|---|---|---|
| unverified purchase | 8.07% | 63.89% | 53.57% | 44.93% |
| near-duplicate text (Jaccard at least 0.8) | 0.06% | 2.84% | 1.19% | 0.80% |
| product burst (5+ reviews, same product, same day) | 0.52% | 7.74% | 7.55% | 6.00% |
| user burst (3+ reviews, same user, same day) | 0.17% | 9.95% | 5.65% | 3.39% |
| reviewer has more than one review | 10.00% | 68.40% | 57.95% | 52.75% |
| rating-sentiment mismatch | 1.73% | 18.32% | 17.42% | 18.99% |
| 5 or more helpful votes | 4.42% | 25.77% | 20.52% | 18.17% |

Facts from the tables:
- The share of unverified purchases among flagged reviews is 63.9% at 1%, 53.6% at 3% and 44.9% at 5% (all reviews: 8.1%).
- The mean number of reviews by the same reviewer is 12.57 (1%), 6.79 (3%) and 4.85 (5%) among flagged reviews, against 1.18, 1.12 and 1.11 among the others.
- Mean helpful votes among flagged reviews: 9.29 (1%), 6.65 (3%), 5.51 (5%); all reviews: 0.94.
- The unverified share, the mean number of reviews by the same reviewer and the mean number of helpful votes among flagged reviews all fall as the threshold rises from 1% to 3% to 5%.

## 4. Stability of the flagged set across random seeds

The forest was refitted with seeds 1 to 4 at the same contamination and compared with the seed-42 flags (Jaccard overlap = shared flagged reviews divided by reviews flagged in either set).

| Contamination | Reviews flagged | Jaccard overlap with seed 42 | Share of seed-42 flagged reviews flagged again |
|---|---|---|---|
| 1% | 2,041 | 0.663 to 0.748 | 0.797 to 0.856 |
| 3% | 6,121 | 0.745 to 0.816 | 0.854 to 0.899 |
| 5% | 10,201 | 0.744 to 0.833 | 0.853 to 0.909 |

The flagged set is only partly stable at every level, and it is more stable at higher contamination. All numbers in the other results files that depend on the exact flagged set (manual-check sample, KPI changes) refer to seed 42.

## 5. Source

- Notebook: section "STEP 6, supervisor feedback", cell "thresholds".
- Earlier enrichment table for 1%, 3% and 5%: `docs/results/step3_suspicious_reviews.md`, section 3b (the values agree).
- Earlier seed-stability numbers at 1% (`docs/results/section_3_4_facts.md`, section 8.3) agree with this table.
