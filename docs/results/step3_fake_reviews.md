# Step 3 Results — Fake Review Detection

All numbers below are copied directly from executed notebook cells in
`Customer_Review.ipynb` (verified via full `nbconvert --execute`), not
estimated. Model choice and contamination reasoning are documented in
`docs/decisions/fake_review_detection.md`.

## 3a. Feature Building (full 204,013-review dataset)

- Verified purchase: 187,545 (91.9%).
- Near-duplicate Jaccard: 153,284 reviews (75.1%) had ≥5 cleaned
  tokens and were eligible; 5,622,145 pairwise comparisons computed in
  1.5 minutes; 117 reviews have `max_jaccard_same_product` ≥ 0.8.
- Review bursts: median same-product-same-day count is 1; 1,057
  reviews are part of a 5+ same-day burst for their product (max 11).
- Reviewer activity: 20,392 reviews belong to users who reviewed more
  than once (max 75 by one user); 346 reviews are part of a 3+
  same-day burst by the same user.
- Rating-sentiment mismatch: 3,535 reviews (1.73%) flagged; 79 reviews
  have no sentiment prediction available.
- Deviation from product average rating: mean ≈0 by construction,
  std 1.22, range -3.88 to +3.50.

Saved to `data/processed/fake_review_features.csv` (204,013 rows ×
10 columns).

## 3b. Contamination Sensitivity Analysis

Baselines (all reviews): 8.1% unverified, 0.057% near-duplicate
(Jaccard ≥ 0.8), 0.518% in a 5+ product-day burst, 0.170% in a 3+
user-day burst.

| Contamination | Flagged | Near-dup enrichment | Product-burst enrichment | User-burst enrichment | Unverified enrichment |
|---|---|---|---|---|---|
| 1% | 2,041 | 49.8× | 14.9× | 58.5× | 7.9× |
| 3% | 6,121 | 20.8× | 14.6× | 33.2× | 6.6× |
| 5% | 10,201 | 14.1× | 11.6× | 19.9× | 5.5× |

Enrichment is highest at 1% against every independent signal and
falls monotonically as contamination increases. **Contamination =
0.01 was chosen** on this basis — see decision doc for the full
reasoning, including that an earlier working value of 0.03 was
replaced once this table existed.

## 3c. Final Model

Isolation Forest, seed=42, 200 estimators, contamination=0.01.
**Flags 2,041 of 204,013 reviews (1.00%)** as suspicious. Saved to
`data/processed/fake_review_flags.csv` (row_id, anomaly_score,
is_suspicious).

## 3d. KPIs: All Reviews vs. Excluding Flagged

| Metric | All reviews | Excluding flagged | Change |
|---|---|---|---|
| Mean rating | 3.892 | 3.894 | +0.002 (negligible) |
| % positive sentiment | 61.00% | 60.97% | -0.03 pp (negligible) |
| % negative sentiment | 13.80% | 13.82% | +0.02 pp (negligible) |
| % verified purchase | 91.93% | 92.49% | +0.56 pp |
| Mean helpful votes | 0.940 | 0.855 | -0.084 (-9.0% relative) |

**Interpretation for Chapter 4**: removing the flagged 1% barely moves
headline rating/sentiment KPIs — expected, given how small a share of
the dataset it is. What changes is composition, not the averages: the
flagged set is disproportionately unverified and disproportionately
carries higher helpful-vote counts than the dataset average. State
this as the actual finding rather than overselling a KPI swing that
isn't there.

## 3e. Manual Review — Pending

200 reviews (100 most anomalous + 100 random control) exported blind
to `data/processed/fake_review_manual_check.csv` for manual labeling
(`is_fake` column, currently empty for all 200 rows). This step must
be done by the thesis author — not the assistant — per the original
task scope. The model's flag and score are kept separately in
`data/processed/fake_review_manual_check_reference.csv` so precision
can be computed once labeling is complete. **Not yet done.**

## Caught during this step

An initial contamination value of 0.03 was used as a working default
while building the pipeline, before the sensitivity-analysis table
existed. Once real numbers were available, 0.01 was clearly the
better-supported choice (highest enrichment against every independent
signal) and the model was refit before anything was written up as
final. A separate, purely cosmetic bug was also caught and fixed: the
manual-review export cell's preview line used `"blind" in dir()` to
decide which dataframe to display, which incorrectly picked up a
stale global variable left over from Step 1a's ground-truth sample
cell (which also used a variable named `blind`) — the notebook
briefly displayed old Step 1 data under the Step 3 header. The actual
saved CSV file was correct throughout; only the inline preview was
wrong. Fixed by using a dedicated `preview_df` variable instead of a
`dir()` check.
