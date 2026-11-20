# Step 3: Manual Check of Flagged vs Random Reviews (round 1)

Answers the supervisor's request to compare suspicious reviews against a random sample in a defined way, and to say how many reviews were inspected. Analysis of the author's round-1 labels (no new labeling round). Numbers come from the notebook section "STEP 6, supervisor feedback", cell "manual check".

Terminology: "flagged" or "suspicious" is the model output. The rater's labels are `suspicious`, `ambiguous` and `no_sign`. Results are the share judged suspicious by one rater. They are not the precision of fake-review detection and do not confirm fraud.

## 1. Design of round 1

- **Sample:** 200 reviews, selected with seed 42. The "flagged top 100" are the 100 reviews with the lowest anomaly score at contamination 0.01 (all 100 are flagged). The "random control" is 100 reviews drawn at random from the reviews that remained after removing those 100. By chance 5 of the 100 controls are flagged by the model and 95 are not.
- **Rater:** the thesis author, one rater. No second rater, so no agreement statistic.
- **Blinding:** the model flag and score were not shown. The rater saw the review text and the star rating, and did not know the group. Product title, verified purchase, review date and number of reviews by the author were not shown.
- **Round-1 labels:** `yes`, `unsure`, `no`, answering "does this review look fake?". They are reported as `suspicious` (yes), `ambiguous` (unsure) and `no_sign` (no). The question was stricter than "is this review suspicious", so the mapping is approximate.
- **File checks:** the author's file `data/processed/fake review.csv` is not modified. Review texts match the dataset in 100% of rows (by `row_id`). The label column mixes upper and lower case (for example `YES`, `No`) and is lower-cased before mapping. **The `rating` column in that file is 10 times the true rating in 100% of rows (mean 40.95 instead of 4.095), probably from a decimal-point conversion when saving in Excel. The labels are not affected, but all rating figures below use the dataset rating by `row_id`, not the column in the file.**

## 2. Labels by group

| Group | n | suspicious | ambiguous | no_sign |
|---|---|---|---|---|
| Flagged top 100 (the 100 most anomalous reviews) | 100 | 21 (21.0%) | 12 (12.0%) | 67 (67.0%) |
| Random control, all | 100 | 10 (10.0%) | 20 (20.0%) | 70 (70.0%) |
| Random control, not flagged | 95 | 9 (9.5%) | 20 (21.1%) | 66 (69.5%) |
| Random control, but flagged by the model | 5 | 1 (20.0%) | 0 (0.0%) | 4 (80.0%) |
| All labeled reviews | 200 | 31 (15.5%) | 32 (16.0%) | 137 (68.5%) |

## 3. Comparisons

Primary comparison: A (the flagged top 100 against the random reviews that are not flagged, which is the contrast of interest). B is the comparison made in round 1. The other rows are additional views of the same data and are listed so that nothing is selected after the fact. Seven comparisons were made and no correction for multiple testing was applied.

Difference is in percentage points with a 95% Newcombe-Wilson interval. Odds ratio with exact conditional 95% interval. Fisher's exact test, two-sided.

| Comparison | Flagged top 100 | Random control | Difference, pp (95% CI) | Risk ratio | Odds ratio (95% CI) | Fisher p |
|---|---|---|---|---|---|---|
| A. Suspicious vs not suspicious: flagged top 100 vs random control, not flagged (primary) | 21/100 (21.0%) | 9/95 (9.5%) | +11.5 (1.3 to 21.5) | 2.22 | 2.53 (1.04 to 6.66) | 0.0296 |
| B. Same, against all 100 random controls (as in round 1) | 21/100 (21.0%) | 10/100 (10.0%) | +11.0 (0.9 to 21.0) | 2.10 | 2.38 (1.00 to 6.03) | 0.0494 |
| C. Same as A, only reviews with 4 or 5 stars | 21/81 (25.9%) | 9/69 (13.0%) | +12.9 (-0.1 to 25.0) | 1.99 | 2.32 (0.93 to 6.25) | 0.0650 |
| D. Same as B, only reviews with 4 or 5 stars | 21/81 (25.9%) | 10/73 (13.7%) | +12.2 (-0.5 to 24.3) | 1.89 | 2.19 (0.90 to 5.67) | 0.0711 |
| E. Suspicious vs no_sign, ambiguous excluded, vs random control, not flagged | 21/88 (23.9%) | 9/75 (12.0%) | +11.9 (-0.2 to 23.2) | 1.99 | 2.29 (0.92 to 6.11) | 0.0677 |
| F. Ambiguous vs not ambiguous, vs random control, not flagged | 12/100 (12.0%) | 20/95 (21.1%) | -9.1 (-19.6 to 1.4) | 0.57 | 0.51 (0.21 to 1.19) | 0.1211 |
| G. Suspicious or ambiguous vs no_sign, vs random control, not flagged | 33/100 (33.0%) | 29/95 (30.5%) | +2.5 (-10.5 to 15.3) | 1.08 | 1.12 (0.59 to 2.15) | 0.7595 |

For reference, the round-1 notebook reported continuity-corrected chi-square tests: p = 0.0507 for B. For A the corrected chi-square p is 0.0422.

Facts from the table:
- The share judged suspicious is 21% in the flagged top 100 and 9.5% in the unflagged controls (A), a difference of 11.5 percentage points. Fisher p = 0.0296 for A and 0.0494 for B. The p-values are below 0.05 in A and B, above 0.05 when only 4 and 5 star reviews are compared (C, D) and when ambiguous reviews are excluded (E).
- The share judged ambiguous is lower in the flagged top 100 (12%) than in the unflagged controls (21.1%): F.
- Suspicious and ambiguous together are 33% of the flagged top 100 and 30.5% of the unflagged controls (G, p = 0.76). The groups differ in how the rater split the doubtful reviews between suspicious and ambiguous, not in how often a review showed any sign.
- The 95% intervals for the difference in A to E are 20 to 25 percentage points wide.

## 4. Sample size and statistical power

Number of reviews inspected: 200 (100 and 100; 100 and 95 in comparison A). Exact power of Fisher's exact test (two-sided, 5% level) to detect a difference between the true shares:

| True shares | Reviews per group | Power |
|---|---|---|
| 21% vs 10% | 100 and 95 | 54.6% |
| 21% vs 10% | 100 and 100 | 51.4% |
| 21% vs 10% | 150 and 150 | 70.7% |
| 21% vs 10% | 200 and 200 | 83.7% |
| 21% vs 10% | 300 and 300 | 95.6% |
| 30% vs 10% | 100 and 95 | 94.0% |

A sample of this size detects a difference of the size seen (21% vs 10%) in about half of such studies. It reliably detects only larger differences (30% vs 10%).

## 5. Facts that help to interpret the result

1. **The flagged top 100 are far from typical flagged reviews.** 93% of them are unverified purchases (random control: 8%), and their authors have written a mean of 45.4 reviews in the dataset (random control: 1.8). Across all 2,041 reviews flagged at 1% the unverified share is 63.9% and the mean is 12.6 reviews per author (`docs/results/step3_thresholds.md`). The results therefore apply to the most extreme 100 reviews, not to all flagged reviews.
2. **Within the top 100 there is no gradient.** The 50 most anomalous: 10 suspicious, 6 ambiguous, 34 no_sign. The next 50: 11, 6, 33.
3. **All 31 suspicious labels are on 4 and 5 star reviews.** No review with 1, 2 or 3 stars was labeled suspicious. The rater saw the rating. The rating mix of the two groups is similar but not equal (mean rating 4.21 flagged, 3.98 control).

| Star rating (dataset) | Flagged top 100 | Random control | suspicious | ambiguous | no_sign |
|---|---|---|---|---|---|
| 1 stars | 5 | 14 | 0 | 1 | 18 |
| 2 stars | 9 | 6 | 0 | 0 | 15 |
| 3 stars | 5 | 7 | 0 | 0 | 12 |
| 4 stars | 22 | 14 | 7 | 1 | 28 |
| 5 stars | 59 | 59 | 24 | 30 | 64 |

4. **The five random controls that are flagged by the model** were labeled: suspicious, no_sign, no_sign, no_sign, no_sign.

## 6. Limits

- One rater, no agreement statistic, no written rubric before labeling.
- The rater saw the star rating, and suspicious labels occur only on 4 and 5 star reviews. A model that flags reviews with 4 or 5 stars more often would produce a difference without being better at finding suspicious behavior (see C and D).
- Round-1 labels answer "does this review look fake?"; mapping them to "suspicious" is approximate.
- Only 100 flagged reviews were labeled, and they are the most extreme ones. The model's flags depend on the random seed (`docs/results/step3_thresholds.md`, section 4), so the exact top 100 would differ with another seed.
- Low power (section 4), wide intervals, and several comparisons without correction.

## 7. Source

- Notebook: round-1 cells (export cell and results cell, earlier in the notebook) and section "STEP 6, supervisor feedback", cell "manual check".
- Reference file with groups and flags: `data/processed/suspicious_review_manual_check_reference.csv`.
- Earlier round-1 numbers: `docs/results/step3_suspicious_reviews.md`, section 3e (counts 137 / 32 / 31 and chi-square p-values agree).
