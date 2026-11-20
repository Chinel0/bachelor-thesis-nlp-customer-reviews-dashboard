# Decision: Suspicious Review Detection Method and Contamination Value

**Date:** 2026-11-03 (manual labeling completed 2026-11-05)
**Terminology:** reviews flagged by the Isolation Forest are called
"suspicious". The model finds statistical anomalies; it does not confirm fraud.
**Status:** Complete. Model fit, flags computed, and manual labeling
of the 200-review export done by the thesis author. The share judged
suspicious by one rater: see "Manual Review" below and
`docs/results/step3_suspicious_reviews.md` section 3e.

## Decision

**Isolation Forest**, scikit-learn, seed=42, 200 estimators,
**contamination = 0.01 (1%)**, fit on 9 standardized behavioral and
linguistic features across the full 204,013-review dataset.

## Columns Available (checked before building anything)

`hair_care_reviews_clean.csv` has: `rating, title, text, asin,
parent_asin, user_id, timestamp, helpful_vote, verified_purchase,
review_length, clean_tokens`. No `review_id` column — the row index
is used as the identifier, consistent with every earlier step in this
notebook.

## Features (9, all standardized with `StandardScaler` before fitting)

1. `verified_purchase` (0/1)
2. `max_jaccard_same_product` — max Jaccard similarity of cleaned
   tokens against any other review of the same product, restricted to
   reviews with ≥5 tokens so short phrases don't register as
   near-duplicates by chance
3. `product_day_burst_count` — reviews for the same product on the
   same calendar day
4. `reviews_by_user` — total reviews by this user in this dataset
5. `user_day_burst_count` — reviews by the same user on the same day
6. `review_length`
7. `helpful_vote`
8. `rating_sentiment_mismatch` — high rating + negative RoBERTa
   sentiment, or low rating + positive sentiment (reuses Step 1's
   predictions)
9. `abs_rating_deviation` — absolute deviation from the product's own
   mean rating, computed within this filtered dataset (not Amazon's
   full-catalog average)

**Stated limitation**: "reviewer activity" is limited to what
`user_id` + `timestamp` support — there is no account-creation date or
cross-category purchase history, so this can only capture repeat/burst
behavior within the hair-care subset, not full account history.

## Contamination Value — Reasoning

No ground truth exists for confirmed fraudulent reviews, so contamination
cannot be tuned against labeled accuracy at this stage. Instead, each
candidate contamination level (1%, 3%, 5%) was checked against four
suspicious patterns already visible in the raw
features — near-exact duplicate text (Jaccard ≥ 0.8), a 5+ same-day
product burst, a 3+ same-day user burst, and being unverified — and
compared to each pattern's baseline rate across *all* reviews.

Baselines (all 204,013 reviews): 8.1% unverified, 0.057% near-duplicate,
0.518% in a 5+ product-day burst, 0.170% in a 3+ user-day burst.

| Contamination | Flagged | Near-dup enrichment | Product-burst enrichment | User-burst enrichment | Unverified enrichment |
|---|---|---|---|---|---|
| 1% | 2,041 | 49.6× | 14.9× | 58.6× | 7.9× |
| 3% | 6,121 | 20.8× | 14.6× | 33.3× | 6.6× |
| 5% | 10,201 | 14.0× | 11.6× | 20.0× | 5.6× |

Enrichment against each of these signals is highest at 1% and drops
as contamination increases. These signals are also model inputs, and
the flagged sets are nested (1% inside 3% inside 5%), so enrichment is
highest at the smallest level by construction. It is a sanity check,
not a selection criterion and not independent validation. See
`docs/results/step3_thresholds.md` for the rule and its limits. **Contamination = 0.01
is used** — flags 2,041 of 204,013 reviews (1.00%).

A first pass through this analysis initially used contamination=0.03
as a working default before the sensitivity table existed. That value
was replaced with 0.01 once the enrichment table existed. The table
favours the smallest level by construction, so 1% is better described
as a pre-specified review budget than as an optimum — recorded here so
the reasoning trail is honest about how the decision was reached.

## KPI Impact (all reviews vs. excluding the 2,041 flagged reviews)

| Metric | All reviews | Excluding flagged | Change |
|---|---|---|---|
| Mean rating | 3.892 | 3.894 | +0.002 (negligible) |
| % positive sentiment | 61.00% | 60.97% | -0.03 pp (negligible) |
| % negative sentiment | 13.80% | 13.82% | +0.02 pp (negligible) |
| % verified purchase | 91.93% | 92.49% | +0.56 pp |
| Mean helpful votes | 0.940 | 0.855 | -0.084 (-9.0% relative) |

Removing the flagged 1% barely moves headline rating/sentiment KPIs —
unsurprising given it's a small share of the dataset. What does move
is composition: the flagged set is disproportionately unverified and
disproportionately carries higher helpful-vote counts than the dataset
average. This is the honest framing for Chapter 4: flagged reviews
concentrate specific, checkable characteristics rather than simply
nudging the averages.

## Manual Review (not labeled by the assistant)

200 reviews — the 100 most anomalous by `decision_function` score plus
100 random reviews from the rest — exported **blind** (no score or
flag visible) to `data/processed/suspicious_review_manual_check.csv`, with
the model's flag and score kept separately in
`suspicious_review_manual_check_reference.csv`.
Same anti-anchoring design as the Step 1a ground-truth sample, and the
same idempotent guard (never regenerates once the file exists, so
in-progress labels are never at risk).

**Result (labeled 2026-11-05, round 1)**: the 100 most anomalous
reviews were judged suspicious by one rater 21% of the time vs. 10% for
random reviews — a ~2x difference, but not conclusively significant at
this sample size (p≈0.05-0.09 depending on how "ambiguous" is treated).
Round-1 labels were yes / unsure / no ("does this review look fake?"),
reported as suspicious / ambiguous / no_sign. See
`docs/results/step3_manual_check.md` for the full analysis.
