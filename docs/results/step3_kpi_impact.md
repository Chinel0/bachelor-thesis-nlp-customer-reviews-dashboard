# Step 3: KPI Impact of Excluding Flagged Reviews (1%, 3%, 5%)

Answers the supervisor's request to quantify the differences in the KPIs before and after filtering, to find which products and categories are most affected, and not to read the changes as improvements in accuracy. Numbers come from the notebook section "STEP 6, supervisor feedback", cell "KPI impact" (Isolation Forest, 200 trees, seed 42, flagged reviews at contamination 1%, 3% and 5%).

Wording: these are changes in KPIs when flagged reviews are left out. A change is not an improvement. Flagged reviews are statistical anomalies, not confirmed fraudulent reviews, and the model has no ground truth for accuracy.

## 1. Definitions

- "All reviews" are the 204,013 reviews. "Excluding flagged" leaves out the reviews flagged at the stated contamination.
- Sentiment shares (positive, neutral, negative) use the reviews that have a RoBERTa label as the denominator (203,934 of 204,013; the other 79 have no text). The earlier Step 3 table (`docs/results/step3_suspicious_reviews.md`, section 3d) used all 204,013 reviews as the denominator for the 1% comparison (61.00% positive instead of 61.03%). The changes are the same to within 0.01 percentage points.
- Absolute change = value excluding flagged minus value for all reviews. Shares are in percentage points (pp). Relative change = percentage change of the value.
- Sub-category is the product group of the hair-care filter (`hair_group`). A product is analysed only if it has at least 50 reviews (all reviews) and at least one review remains after exclusion.

## 2. Overall

### 1% contamination (2,041 reviews flagged)

| Metric | All reviews | Excluding flagged | Absolute change | Relative change |
|---|---|---|---|---|
| Reviews | 204,013 | 201,972 | -2,041 | -1.00% |
| Mean rating (stars) | 3.8923 | 3.8938 | +0.0015 | +0.04% |
| Positive sentiment (% of reviews with a label) | 61.03% | 61.00% | -0.03 pp | -0.05% |
| Neutral sentiment (% of reviews with a label) | 25.17% | 25.18% | +0.01 pp | +0.04% |
| Negative sentiment (% of reviews with a label) | 13.81% | 13.82% | +0.02 pp | +0.14% |
| Verified purchase (%) | 91.93% | 92.49% | +0.56 pp | +0.61% |
| Mean helpful votes | 0.940 | 0.855 | -0.084 | -8.98% |

### 3% contamination (6,121 reviews flagged)

| Metric | All reviews | Excluding flagged | Absolute change | Relative change |
|---|---|---|---|---|
| Reviews | 204,013 | 197,892 | -6,121 | -3.00% |
| Mean rating (stars) | 3.8923 | 3.8974 | +0.0051 | +0.13% |
| Positive sentiment (% of reviews with a label) | 61.03% | 60.93% | -0.09 pp | -0.15% |
| Neutral sentiment (% of reviews with a label) | 25.17% | 25.23% | +0.06 pp | +0.25% |
| Negative sentiment (% of reviews with a label) | 13.81% | 13.84% | +0.03 pp | +0.23% |
| Verified purchase (%) | 91.93% | 93.34% | +1.41 pp | +1.53% |
| Mean helpful votes | 0.940 | 0.763 | -0.177 | -18.79% |

### 5% contamination (10,201 reviews flagged)

| Metric | All reviews | Excluding flagged | Absolute change | Relative change |
|---|---|---|---|---|
| Reviews | 204,013 | 193,812 | -10,201 | -5.00% |
| Mean rating (stars) | 3.8923 | 3.9033 | +0.0110 | +0.28% |
| Positive sentiment (% of reviews with a label) | 61.03% | 60.89% | -0.14 pp | -0.23% |
| Neutral sentiment (% of reviews with a label) | 25.17% | 25.33% | +0.16 pp | +0.65% |
| Negative sentiment (% of reviews with a label) | 13.81% | 13.78% | -0.03 pp | -0.19% |
| Verified purchase (%) | 91.93% | 93.87% | +1.94 pp | +2.11% |
| Mean helpful votes | 0.940 | 0.699 | -0.240 | -25.59% |

### What the flagged reviews look like

| Group | Reviews | Mean rating | Positive | Neutral | Negative | Verified | Mean helpful votes |
|---|---|---|---|---|---|---|---|
| All reviews | 204,013 | 3.892 | 61.0% | 25.2% | 13.8% | 91.9% | 0.94 |
| Flagged at 1% | 2,041 | 3.740 | 64.0% | 24.1% | 12.0% | 36.1% | 9.29 |
| Flagged at 3% | 6,121 | 3.726 | 64.1% | 23.2% | 12.8% | 46.4% | 6.65 |
| Flagged at 5% | 10,201 | 3.683 | 63.6% | 22.1% | 14.3% | 55.1% | 5.51 |

## 3. By sub-category

Each cell shows: all reviews / excluding flagged / change. Neutral shows only the change.

### 1% contamination

| Sub-category | Reviews | Flagged | Mean rating | Positive | Neutral | Negative |
|---|---|---|---|---|---|---|
| Wigs and extensions | 53,976 | 592 (1.10%) | 3.639 / 3.636 / -0.0025 | 56.52% / 56.44% / -0.08 pp | +0.01 pp | 18.31% / 18.38% / +0.07 pp |
| Tools | 23,409 | 225 (0.96%) | 3.855 / 3.861 / +0.0060 | 59.64% / 59.61% / -0.04 pp | +0.05 pp | 13.98% / 13.97% / -0.01 pp |
| Generic hair mention | 31,591 | 217 (0.69%) | 3.865 / 3.866 / +0.0007 | 58.98% / 58.96% / -0.02 pp | +0.00 pp | 13.65% / 13.66% / +0.01 pp |
| Formulation | 40,894 | 587 (1.44%) | 4.097 / 4.102 / +0.0047 | 64.40% / 64.39% / -0.01 pp | -0.01 pp | 12.09% / 12.11% / +0.02 pp |
| Accessories | 54,143 | 420 (0.78%) | 4.022 / 4.024 / +0.0019 | 64.77% / 64.78% / +0.00 pp | +0.01 pp | 10.62% / 10.61% / -0.01 pp |

### 3% contamination

| Sub-category | Reviews | Flagged | Mean rating | Positive | Neutral | Negative |
|---|---|---|---|---|---|---|
| Wigs and extensions | 53,976 | 1,574 (2.92%) | 3.639 / 3.636 / -0.0033 | 56.52% / 56.35% / -0.17 pp | +0.02 pp | 18.31% / 18.45% / +0.14 pp |
| Tools | 23,409 | 722 (3.08%) | 3.855 / 3.867 / +0.0113 | 59.64% / 59.47% / -0.17 pp | +0.22 pp | 13.98% / 13.94% / -0.05 pp |
| Generic hair mention | 31,591 | 795 (2.52%) | 3.865 / 3.870 / +0.0046 | 58.98% / 58.94% / -0.04 pp | -0.01 pp | 13.65% / 13.70% / +0.05 pp |
| Formulation | 40,894 | 1,777 (4.35%) | 4.097 / 4.111 / +0.0131 | 64.40% / 64.41% / +0.01 pp | +0.02 pp | 12.09% / 12.06% / -0.03 pp |
| Accessories | 54,143 | 1,253 (2.31%) | 4.022 / 4.029 / +0.0067 | 64.77% / 64.69% / -0.08 pp | +0.09 pp | 10.62% / 10.62% / -0.01 pp |

### 5% contamination

| Sub-category | Reviews | Flagged | Mean rating | Positive | Neutral | Negative |
|---|---|---|---|---|---|---|
| Wigs and extensions | 53,976 | 2,603 (4.82%) | 3.639 / 3.638 / -0.0005 | 56.52% / 56.20% / -0.32 pp | +0.11 pp | 18.31% / 18.51% / +0.21 pp |
| Tools | 23,409 | 1,192 (5.09%) | 3.855 / 3.877 / +0.0215 | 59.64% / 59.55% / -0.10 pp | +0.31 pp | 13.98% / 13.78% / -0.21 pp |
| Generic hair mention | 31,591 | 1,380 (4.37%) | 3.865 / 3.875 / +0.0103 | 58.98% / 58.90% / -0.08 pp | +0.08 pp | 13.65% / 13.64% / -0.01 pp |
| Formulation | 40,894 | 2,833 (6.93%) | 4.097 / 4.120 / +0.0227 | 64.40% / 64.55% / +0.15 pp | +0.08 pp | 12.09% / 11.87% / -0.23 pp |
| Accessories | 54,143 | 2,193 (4.05%) | 4.022 / 4.034 / +0.0121 | 64.77% / 64.58% / -0.19 pp | +0.24 pp | 10.62% / 10.58% / -0.04 pp |

## 4. By product (products with at least 50 reviews)

464 products have at least 50 reviews and together hold 58,747 of the 204,013 reviews (28.8%). The statements below apply to these products only.

Change in each product's mean rating when flagged reviews are excluded:

| Contamination | Products | Products with at least one flagged review | Median absolute change | Mean absolute change | Largest absolute change | Products with change of at least 0.1 stars |
|---|---|---|---|---|---|---|
| 1% | 464 | 191 | 0.0000 | 0.0096 | 0.0938 | 0 |
| 3% | 464 | 336 | 0.0152 | 0.0230 | 0.1505 | 12 |
| 5% | 464 | 402 | 0.0238 | 0.0347 | 0.2455 | 31 |

### The 10 products with the largest absolute change in mean rating

Ranked by the absolute change in mean rating (ties by number of flagged reviews). Each rating cell shows: all reviews / excluding flagged / change. Positive and negative show the change in percentage points. Flagged shows the number and share of the product's reviews that are flagged.

#### 1% contamination

| # | Product | ASIN | Sub-category | Reviews | Flagged | Mean rating | Positive | Negative |
|---|---|---|---|---|---|---|---|---|
| 1 | Rated Green - Hibiscus Moisturizing Scalp Pack - Tube - 6.76... | B083PXJBVY | Formulation | 107 | 5 (4.7%) | 4.514 / 4.608 / +0.094 | +0.02 pp | +0.27 pp |
| 2 | American International Industries Clean + Easy Deluxe Electr... | B00011JN5G | Generic hair mention | 203 | 12 (5.9%) | 2.783 / 2.691 / -0.092 | +0.56 pp | +1.73 pp |
| 3 | Professional Hair Straightener Brush Best for Beauty 40W Dig... | B01GJF555O | Tools | 51 | 4 (7.8%) | 3.471 / 3.383 / -0.088 | +2.38 pp | +1.84 pp |
| 4 | OKAY BLACK JAMAICAN CASTOR OIL MOISTURE GROWTH SHAMPOO 12oz ... | B0CDNZ7F2V | Formulation | 281 | 12 (4.3%) | 4.431 / 4.509 / +0.079 | +0.31 pp | -0.10 pp |
| 5 | MANSCAPED® The Perfect Duo 4.0 Contains: The Lawn Mower™ 4.0... | B099BLC99J | Tools | 173 | 5 (2.9%) | 3.578 / 3.655 / +0.077 | -1.50 pp | +0.50 pp |
| 6 | Scruples High Definition Hair Spray for Men & Women (Pack of... | B01M5K6IBJ | Formulation | 51 | 1 (2.0%) | 4.686 / 4.760 / +0.074 | -0.55 pp | +0.08 pp |
| 7 | Purple Shampoo and Conditioner Set - Sulfate Free Salon Grad... | B082RD77G5 | Formulation | 474 | 22 (4.6%) | 2.901 / 2.827 / -0.073 | -1.47 pp | +0.96 pp |
| 8 | Aussie Miracle Curls Co-Wash 16.9 Ounce (500ml) (3 Pack) | B07K3QD4Y7 | Formulation | 53 | 1 (1.9%) | 4.717 / 4.788 / +0.071 | -0.40 pp | +0.15 pp |
| 9 | WenHairCare Sweet Almond Mint - Cleanses, Nourishes and Rest... | B079HF1LRD | Generic hair mention | 81 | 2 (2.5%) | 4.309 / 4.380 / +0.071 | +0.52 pp | +0.25 pp |
| 10 | Detangler Brush Natural Boar Bristle, Set of 2, for Men, Wom... | B07G7B3F1F | Formulation | 64 | 2 (3.1%) | 4.672 / 4.742 / +0.070 | -0.50 pp | +0.10 pp |

#### 3% contamination

| # | Product | ASIN | Sub-category | Reviews | Flagged | Mean rating | Positive | Negative |
|---|---|---|---|---|---|---|---|---|
| 1 | Scruples High Definition Hair Spray for Men & Women (Pack of... | B01M5K6IBJ | Formulation | 51 | 2 (3.9%) | 4.686 / 4.837 / +0.150 | -1.12 pp | +0.16 pp |
| 2 | Turbie Twist 100% Cotton Hair Towel Wrap for Women and Men (... | B00VG0RQCS | Generic hair mention | 54 | 2 (3.7%) | 4.463 / 4.596 / +0.133 | -1.07 pp | +0.07 pp |
| 3 | Belifu Ionic Hair Straightener Brush Dual Voltage with Silic... | B07S5GYK14 | Tools | 333 | 47 (14.1%) | 4.174 / 4.304 / +0.130 | +1.66 pp | -1.87 pp |
| 4 | Rated Green - Hibiscus Moisturizing Scalp Pack - Tube - 6.76... | B083PXJBVY | Formulation | 107 | 10 (9.3%) | 4.514 / 4.639 / +0.125 | +2.10 pp | -1.48 pp |
| 5 | Professional Hair Straightener Brush Best for Beauty 40W Dig... | B01GJF555O | Tools | 51 | 5 (9.8%) | 3.471 / 3.348 / -0.123 | +1.41 pp | +2.34 pp |
| 6 | Scunci No Slip Grip Evolution Super Bandz Hair Elastics, 6 p... | B005GMXOJG | Generic hair mention | 66 | 6 (9.1%) | 3.394 / 3.517 / +0.123 | -3.94 pp | +2.12 pp |
| 7 | American International Industries Clean + Easy Deluxe Electr... | B00011JN5G | Generic hair mention | 203 | 17 (8.4%) | 2.783 / 2.661 / -0.122 | -0.35 pp | +2.52 pp |
| 8 | Brazilian Virgin Hair Straight 1 Bundle 100% Unprocessed Bra... | B084JLBN7C | Wigs and extensions | 66 | 5 (7.6%) | 4.015 / 4.131 / +0.116 | +3.72 pp | -0.90 pp |
| 9 | Wazor 1875W Hair Dryer Ceramic Negative Ionic Blow Dryer Wit... | B071SDPZ3Z | Tools | 50 | 2 (4.0%) | 3.620 / 3.729 / +0.109 | +0.33 pp | -1.50 pp |
| 10 | 1500 Pieces Clear Rubber Hair Bands Hair Elastics Ties with ... | B076ZLL25S | Generic hair mention | 53 | 2 (3.8%) | 4.151 / 4.255 / +0.104 | +2.66 pp | -1.44 pp |

#### 5% contamination

| # | Product | ASIN | Sub-category | Reviews | Flagged | Mean rating | Positive | Negative |
|---|---|---|---|---|---|---|---|---|
| 1 | Pantene Pro-V Truly Natural Hair Co-Wash Conditioner 22.8 Fl... | B00B1O8AYC | Formulation | 73 | 21 (28.8%) | 4.370 / 4.615 / +0.246 | +11.72 pp | -4.93 pp |
| 2 | Belifu Ionic Hair Straightener Brush Dual Voltage with Silic... | B07S5GYK14 | Tools | 333 | 72 (21.6%) | 4.174 / 4.368 / +0.194 | +1.98 pp | -2.25 pp |
| 3 | Splat Original Complete Hair Dye Kit in Pink Fetish | B001540XWK | Formulation | 206 | 54 (26.2%) | 3.427 / 3.618 / +0.191 | +7.35 pp | +2.47 pp |
| 4 | Rated Green - Hibiscus Moisturizing Scalp Pack - Tube - 6.76... | B083PXJBVY | Formulation | 107 | 15 (14.0%) | 4.514 / 4.685 / +0.171 | +2.23 pp | -2.35 pp |
| 5 | Brazilian Virgin Hair Straight 1 Bundle 100% Unprocessed Bra... | B084JLBN7C | Wigs and extensions | 66 | 6 (9.1%) | 4.015 / 4.183 / +0.168 | +4.88 pp | -0.76 pp |
| 6 | Viori Hair Shampoo & Conditioner Bamboo Bar Holder | B0B86TKMP8 | Formulation | 91 | 5 (5.5%) | 3.824 / 3.988 / +0.164 | +1.78 pp | -2.66 pp |
| 7 | Professional Hair Straightener Brush Best for Beauty 40W Dig... | B01GJF555O | Tools | 51 | 6 (11.8%) | 3.471 / 3.311 / -0.159 | +0.39 pp | +2.88 pp |
| 8 | Large Claw Clips Big Claw Hair Clips for Women Non Slip Grip... | B08YR18S1B | Accessories | 53 | 3 (5.7%) | 3.981 / 4.140 / +0.159 | -0.04 pp | -1.21 pp |
| 9 | 4000PCS Clear Hair Elastics | B07WJR4NC4 | Generic hair mention | 67 | 5 (7.5%) | 3.866 / 4.016 / +0.150 | +0.10 pp | -2.14 pp |
| 10 | Scruples High Definition Hair Spray for Men & Women (Pack of... | B01M5K6IBJ | Formulation | 51 | 3 (5.9%) | 4.686 / 4.833 / +0.147 | +0.37 pp | -1.84 pp |

## 5. Facts from the tables

- At 1%: the mean rating changes by +0.0060 stars in Tools (largest) and by +0.0007 in Generic hair mention (smallest). The flagged share is highest in Formulation (1.44%) and lowest in Generic hair mention (0.69%).
- At 3%: the mean rating changes by +0.0131 stars in Formulation (largest) and by -0.0033 in Wigs and extensions (smallest). The flagged share is highest in Formulation (4.35%) and lowest in Accessories (2.31%).
- At 5%: the mean rating changes by +0.0227 stars in Formulation (largest) and by -0.0005 in Wigs and extensions (smallest). The flagged share is highest in Formulation (6.93%) and lowest in Accessories (4.05%).
- Overall mean rating changes by +0.0015 (1%), +0.0051 (3%) and +0.0110 (5%) stars; the positive share changes by -0.03, -0.09 and -0.14 percentage points.
- Among the 464 products with at least 50 reviews, 191 have at least one flagged review at 1%, 336 at 3% and 402 at 5%. The largest change in a product's mean rating is 0.094 stars at 1%, 0.150 at 3% and 0.246 at 5%. The number of products with a change of at least 0.1 stars is 0, 12 and 31.
- The mean rating of the flagged reviews (3.740 at 1%) is lower than the mean rating of all reviews (3.892), while their positive share (64.0%) is higher than the overall positive share (61.0%). Removing them therefore raises the mean rating slightly and lowers the positive share slightly.

## 6. Notes for interpretation

- Ranking by the largest change selects extremes among 464 products. The ten products listed have 1 to 22 flagged reviews at 1%, 2 to 47 at 3% and 3 to 72 at 5%, so each change rests on the ratings of those flagged reviews.
- A change in a mean rating depends on the ratings of the flagged reviews. The flagged reviews have a lower mean rating than all reviews, so excluding them raises the average slightly. This does not show that the flagged reviews are inauthentic, or that the remaining average is more accurate.
- The flagged set depends on the random seed and the contamination value (`docs/results/step3_thresholds.md`). The numbers above are for seed 42.
- The flagged reviews are concentrated among unverified purchases and reviewers with many reviews (`docs/results/step3_thresholds.md`, section 3), so exclusion also changes the composition of the reviews that remain (verified share, helpful votes).

## 7. Source

- Notebook: section "STEP 6, supervisor feedback", cell "KPI impact".
- Earlier comparison at 1%: `docs/results/step3_suspicious_reviews.md`, section 3d. The mean rating (3.892 to 3.894), positive (61.00% to 60.97% there, 61.03% to 61.00% here, different denominator), verified (91.93% to 92.49%) and mean helpful votes (0.940 to 0.855) agree.
