# Step 3 Results — Suspicious Review Detection

All numbers below are copied directly from executed notebook cells in
`Customer_Review.ipynb` (verified via full `nbconvert --execute`), not
estimated. Model choice and contamination reasoning are documented in
`docs/decisions/suspicious_review_detection.md`.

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

Saved to `data/processed/suspicious_review_features.csv` (204,013 rows ×
10 columns).

## 3b. Contamination Sensitivity Analysis

Baselines (all reviews): 8.1% unverified, 0.057% near-duplicate
(Jaccard ≥ 0.8), 0.518% in a 5+ product-day burst, 0.170% in a 3+
user-day burst.

| Contamination | Flagged | Near-dup enrichment | Product-burst enrichment | User-burst enrichment | Unverified enrichment |
|---|---|---|---|---|---|
| 1% | 2,041 | 49.6× | 14.9× | 58.6× | 7.9× |
| 3% | 6,121 | 20.8× | 14.6× | 33.3× | 6.6× |
| 5% | 10,201 | 14.0× | 11.6× | 20.0× | 5.6× |

*(Corrected 2026-11-10: enrichment values recomputed exactly from the feature file; the first version of this table used rounded baselines and was off by up to 0.2.)*

Enrichment is highest at 1% against every signal and falls as
contamination increases. These signals are also model inputs and the
flagged sets are nested, so enrichment tends to be highest at the smallest
level. **Contamination =
0.01 was chosen** as a review budget, not as an optimum; see
`docs/results/step3_thresholds.md` for the rule and its limits, and the
decision doc for the history (an earlier working value of 0.03 was
replaced once this table existed).

## 3c. Final Model

Isolation Forest, seed=42, 200 estimators, contamination=0.01.
**Flags 2,041 of 204,013 reviews (1.00%)** as suspicious. Saved to
`data/processed/suspicious_review_flags.csv` (row_id, anomaly_score,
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

## 3e. Manual Review — Complete (labeled 2026-11-05)

200 reviews (100 most anomalous + 100 random control) labeled by the
thesis author in round 1, blind to group. Round-1 labels were yes /
unsure / no ("does this review look fake?"), reported here as suspicious /
ambiguous / no_sign: 137 no_sign, 32 ambiguous, 31 suspicious.

| Group | n | no_sign | ambiguous | suspicious |
|---|---|---|---|---|
| Model-flagged | 100 | 67% | 12% | **21%** |
| Random control | 100 | 70% | 20% | **10%** |

The 100 most anomalous reviews were judged suspicious by one rater about
**2x more often** than random reviews (21% vs. 10%). Significance tests on this 100-vs-100
sample: chi2=3.818, p=0.0507 (ambiguous counted as not suspicious); chi2=2.881,
p=0.0897 (ambiguous excluded). Both sit right at the conventional 0.05
threshold rather than clearing it convincingly.

**Framing**: this is the share judged suspicious by one rater. It is
not the precision of fake-review detection and not confirmed fraud. It
is suggestive evidence that the flagged reviews differ from random
reviews, but it is not conclusive at this sample size (100 per group).
Detecting fake reviews from behavioral/linguistic features alone,
without strong ground truth, is a recognized hard problem in the
literature.

**RQ4 answer, combining 3d and 3e**: unsupervised anomaly detection
(Isolation Forest) identifies a small (1%), behaviorally distinct set
of reviews with a directionally higher — though not conclusively
significant — share judged suspicious by one rater. Excluding
these reviews shifts review *composition* (verification rate,
helpful-vote patterns) more than it shifts headline sentiment/rating
KPIs, which barely move.

## Caught during this step

An initial contamination value of 0.03 was used as a working default
while building the pipeline, before the sensitivity-analysis table
existed. Once real numbers were available, 0.01 was clearly the
better-supported choice (highest enrichment among the three levels tested, which is not an
optimum; see step3_thresholds.md) and the model was refit before anything was written up as
final. A separate, purely cosmetic bug was also caught and fixed: the
manual-review export cell's preview line used `"blind" in dir()` to
decide which dataframe to display, which incorrectly picked up a
stale global variable left over from Step 1a's ground-truth sample
cell (which also used a variable named `blind`) — the notebook
briefly displayed old Step 1 data under the Step 3 header. The actual
saved CSV file was correct throughout; only the inline preview was
wrong. Fixed by using a dedicated `preview_df` variable instead of a
`dir()` check.

## KPI changes by subcategory

Added after the supervisor asked (RQ4) to quantify the differences in the sentiment KPIs before and after excluding the flagged reviews and to see which products or categories are most affected. Source: notebook cell "Step 6e" (the last cells of `Customer_Review.ipynb`), executed with `nbconvert` without error (142 cells). It uses the saved seed-42 flags of the dashboard export (`data/star_schema/fact_reviews.csv`, columns `is_suspicious_1pct`, `_3pct`, `_5pct`) and does not refit the Isolation Forest. Sentiment shares use the reviews with a sentiment label as the denominator (203,934 overall). Each cell shows: all reviews / excluding flagged / change. Changes in percentage points (pp) for the shares. A change in a KPI does not mean that the KPI became more accurate. The numbers below are copied from the executed output.

Check: the "Overall" rows reproduce the values in the thesis (flagged 2,041 / 6,121 / 10,201; change in mean rating +0.0015 / +0.0051 / +0.0110; at 1%: mean rating 3.892 to 3.894, positive 61.03% to 61.00%, negative 13.81% to 13.82%, verified 91.93% to 92.49%, mean helpful votes 0.940 to 0.855). The notebook asserts this, and the cell printed "Overall rows reproduce the thesis values."

Pantene Pro-V Truly Natural Hair Co-Wash Conditioner 22.8 Fl Oz at 5%: 73 reviews, 21 flagged, mean rating 4.369863 to 4.615385, change +0.245522 from the unrounded values. This rounds to +0.246 (the difference of the rounded means 4.615 and 4.370 would give +0.245).

### 1% contamination

| Group | Reviews | Flagged (share) | Mean rating | Positive % (pp) | Negative % (pp) | Verified % (pp) | Mean helpful votes |
|---|---|---|---|---|---|---|---|
| Overall | 204,013 | 2,041 (1.00%) | 3.8923 / 3.8938 / +0.0015 | 61.03 / 61.00 / -0.03 | 13.81 / 13.82 / +0.02 | 91.93 / 92.49 / +0.56 | 0.940 / 0.855 / -0.084 |
| Wigs and extensions | 53,976 | 592 (1.10%) | 3.6388 / 3.6364 / -0.0025 | 56.52 / 56.44 / -0.08 | 18.31 / 18.38 / +0.07 | 94.11 / 94.77 / +0.65 | 1.363 / 1.291 / -0.072 |
| Accessories | 54,143 | 420 (0.78%) | 4.0220 / 4.0238 / +0.0019 | 64.77 / 64.78 / +0.00 | 10.62 / 10.61 / -0.01 | 93.64 / 94.10 / +0.46 | 0.524 / 0.497 / -0.028 |
| Formulation | 40,894 | 587 (1.44%) | 4.0974 / 4.1022 / +0.0047 | 64.40 / 64.39 / -0.01 | 12.09 / 12.11 / +0.02 | 88.22 / 89.00 / +0.79 | 0.979 / 0.848 / -0.131 |
| Tools | 23,409 | 225 (0.96%) | 3.8553 / 3.8613 / +0.0060 | 59.64 / 59.61 / -0.04 | 13.98 / 13.97 / -0.01 | 88.50 / 88.95 / +0.46 | 0.743 / 0.655 / -0.089 |
| Generic hair mention | 31,591 | 217 (0.69%) | 3.8650 / 3.8657 / +0.0007 | 58.98 / 58.96 / -0.02 | 13.65 / 13.66 / +0.01 | 92.61 / 92.96 / +0.35 | 1.023 / 0.885 / -0.138 |

### 3% contamination

| Group | Reviews | Flagged (share) | Mean rating | Positive % (pp) | Negative % (pp) | Verified % (pp) | Mean helpful votes |
|---|---|---|---|---|---|---|---|
| Overall | 204,013 | 6,121 (3.00%) | 3.8923 / 3.8974 / +0.0051 | 61.03 / 60.93 / -0.09 | 13.81 / 13.84 / +0.03 | 91.93 / 93.34 / +1.41 | 0.940 / 0.763 / -0.177 |
| Wigs and extensions | 53,976 | 1,574 (2.92%) | 3.6388 / 3.6356 / -0.0033 | 56.52 / 56.35 / -0.17 | 18.31 / 18.45 / +0.14 | 94.11 / 95.28 / +1.17 | 1.363 / 1.147 / -0.215 |
| Accessories | 54,143 | 1,253 (2.31%) | 4.0220 / 4.0287 / +0.0067 | 64.77 / 64.69 / -0.08 | 10.62 / 10.62 / -0.01 | 93.64 / 94.78 / +1.14 | 0.524 / 0.458 / -0.066 |
| Formulation | 40,894 | 1,777 (4.35%) | 4.0974 / 4.1105 / +0.0131 | 64.40 / 64.41 / +0.01 | 12.09 / 12.06 / -0.03 | 88.22 / 90.39 / +2.17 | 0.979 / 0.750 / -0.228 |
| Tools | 23,409 | 722 (3.08%) | 3.8553 / 3.8666 / +0.0113 | 59.64 / 59.47 / -0.17 | 13.98 / 13.94 / -0.05 | 88.50 / 90.06 / +1.56 | 0.743 / 0.594 / -0.149 |
| Generic hair mention | 31,591 | 795 (2.52%) | 3.8650 / 3.8696 / +0.0046 | 58.98 / 58.94 / -0.04 | 13.65 / 13.70 / +0.05 | 92.61 / 93.70 / +1.09 | 1.023 / 0.773 / -0.250 |

### 5% contamination

| Group | Reviews | Flagged (share) | Mean rating | Positive % (pp) | Negative % (pp) | Verified % (pp) | Mean helpful votes |
|---|---|---|---|---|---|---|---|
| Overall | 204,013 | 10,201 (5.00%) | 3.8923 / 3.9033 / +0.0110 | 61.03 / 60.89 / -0.14 | 13.81 / 13.78 / -0.03 | 91.93 / 93.87 / +1.94 | 0.940 / 0.699 / -0.240 |
| Wigs and extensions | 53,976 | 2,603 (4.82%) | 3.6388 / 3.6383 / -0.0005 | 56.52 / 56.20 / -0.32 | 18.31 / 18.51 / +0.21 | 94.11 / 95.55 / +1.44 | 1.363 / 1.034 / -0.329 |
| Accessories | 54,143 | 2,193 (4.05%) | 4.0220 / 4.0341 / +0.0121 | 64.77 / 64.58 / -0.19 | 10.62 / 10.58 / -0.04 | 93.64 / 95.20 / +1.56 | 0.524 / 0.435 / -0.090 |
| Formulation | 40,894 | 2,833 (6.93%) | 4.0974 / 4.1201 / +0.0227 | 64.40 / 64.55 / +0.15 | 12.09 / 11.87 / -0.23 | 88.22 / 91.36 / +3.14 | 0.979 / 0.686 / -0.293 |
| Tools | 23,409 | 1,192 (5.09%) | 3.8553 / 3.8768 / +0.0215 | 59.64 / 59.55 / -0.10 | 13.98 / 13.78 / -0.21 | 88.50 / 90.77 / +2.28 | 0.743 / 0.556 / -0.188 |
| Generic hair mention | 31,591 | 1,380 (4.37%) | 3.8650 / 3.8752 / +0.0103 | 58.98 / 58.90 / -0.08 | 13.65 / 13.64 / -0.01 | 92.61 / 94.14 / +1.53 | 1.023 / 0.707 / -0.316 |

### Top 5 products by absolute change in mean rating, 1% (products with at least 50 reviews)

| Product | Reviews | Flagged | Mean before | Mean after | Change |
|---|---|---|---|---|---|
| Rated Green - Hibiscus Moisturizing Scalp Pack - Tube - 6.76 fl. oz. Cold Brewed Organic Hibiscus with Natural Honey - Softening Hair Mask for Women & Men | 107 | 5 | 4.5140 | 4.6078 | +0.0938 |
| American International Industries Clean + Easy Deluxe Electrolysis Home for Coarse Hair | 203 | 12 | 2.7833 | 2.6911 | -0.0922 |
| Professional Hair Straightener Brush Best for Beauty 40W Digital Electric Straightening Comb Styles Silky Look | 51 | 4 | 3.4706 | 3.3830 | -0.0876 |
| OKAY BLACK JAMAICAN CASTOR OIL MOISTURE GROWTH SHAMPOO 12oz / 355ml | 281 | 12 | 4.4306 | 4.5093 | +0.0787 |
| MANSCAPED® The Perfect Duo 4.0 Contains: The Lawn Mower™ 4.0 Waterproof Electric Trimmer and The Weed Whacker™ Nose and Ear Hair Trimmer | 173 | 5 | 3.5780 | 3.6548 | +0.0767 |

### Top 5 products by absolute change in mean rating, 3% (products with at least 50 reviews)

| Product | Reviews | Flagged | Mean before | Mean after | Change |
|---|---|---|---|---|---|
| Scruples High Definition Hair Spray for Men & Women (Pack of 3) Shaping, Volumizing, Texturizing Setting Spray for Shine and Frizz Control - Suitable For All Hair Types - 10.6 Ounce | 51 | 2 | 4.6863 | 4.8367 | +0.1505 |
| Turbie Twist 100% Cotton Hair Towel Wrap for Women and Men (4 Pack) | 54 | 2 | 4.4630 | 4.5962 | +0.1332 |
| Belifu Ionic Hair Straightener Brush Dual Voltage with Silicone Mat Pouch for Safe Storage, Straightening Comb Protect Sensitive Scalp, 30s Fast Ceramic Heating, Auto Off,with Comb Cleaner and Glove | 333 | 47 | 4.1742 | 4.3042 | +0.1300 |
| Rated Green - Hibiscus Moisturizing Scalp Pack - Tube - 6.76 fl. oz. Cold Brewed Organic Hibiscus with Natural Honey - Softening Hair Mask for Women & Men | 107 | 10 | 4.5140 | 4.6392 | +0.1252 |
| Professional Hair Straightener Brush Best for Beauty 40W Digital Electric Straightening Comb Styles Silky Look | 51 | 5 | 3.4706 | 3.3478 | -0.1228 |

### Top 5 products by absolute change in mean rating, 5% (products with at least 50 reviews)

| Product | Reviews | Flagged | Mean before | Mean after | Change |
|---|---|---|---|---|---|
| Pantene Pro-V Truly Natural Hair Co-Wash Conditioner 22.8 Fl Oz | 73 | 21 | 4.3699 | 4.6154 | +0.2455 |
| Belifu Ionic Hair Straightener Brush Dual Voltage with Silicone Mat Pouch for Safe Storage, Straightening Comb Protect Sensitive Scalp, 30s Fast Ceramic Heating, Auto Off,with Comb Cleaner and Glove | 333 | 72 | 4.1742 | 4.3678 | +0.1936 |
| Splat Original Complete Hair Dye Kit in Pink Fetish | 206 | 54 | 3.4272 | 3.6184 | +0.1912 |
| Rated Green - Hibiscus Moisturizing Scalp Pack - Tube - 6.76 fl. oz. Cold Brewed Organic Hibiscus with Natural Honey - Softening Hair Mask for Women & Men | 107 | 15 | 4.5140 | 4.6848 | +0.1708 |
| Brazilian Virgin Hair Straight 1 Bundle 100% Unprocessed Brazilian Straight Human Hair Weave Bundles Weaving Natural Black Color(22", 1Bundle) | 66 | 6 | 4.0152 | 4.1833 | +0.1682 |

Pantene check at 5%:
              n  flagged  rating_all  rating_excl    change
product_key                                                
B00B1O8AYC   73       21    4.369863     4.615385  0.245522
