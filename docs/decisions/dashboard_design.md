# Decision: Power BI Dashboard Design (RQ-driven layout)

**Date:** 2026-11-09. **Updated:** 2026-11-20 (supervisor feedback: "suspicious" terminology, threshold selector, sentiment denominators, scenario test).
**Status:** Planned, not built. The `.pbix` has to be built in Power BI Desktop. This doc gives the page layout, data model, DAX and the values the finished dashboard must reproduce.

Terminology: reviews flagged by the Isolation Forest are called "suspicious". The model finds statistical anomalies and does not confirm fraud. Comparisons of KPIs with and without suspicious reviews are called "changes", never "improvements".

## Decision

One page per research question, plus an overview and a method page. Each page answers one RQ, so the dashboard maps onto Chapter 4 and onto RQ2 ("how are NLP results modeled and visualized in a BI dashboard").

| Page | RQ | Question the page answers |
|---|---|---|
| 1. Overview | RQ2 | What are the headline KPIs, and how do they change by period and sub-category? |
| 2. Sentiment and Topics | RQ1 / RQ2 | What do customers talk about, and how do they feel about each theme? |
| 3. Rating vs Text | RQ3 | Does text sentiment add information the star rating hides? |
| 4. Suspicious Reviews | RQ4 | Which reviews are flagged at the selected threshold, and what changes when they are left out? |
| 5. Method and Limits | all | How accurate are the models? What should a reader not over-trust? |

## Data model

Source: `data/star_schema/*.csv` (built by the Step 4 cell in `Customer_Review.ipynb`, updated 2026-11-20).

Tables: `fact_reviews`, `dim_date`, `dim_product`, `dim_sentiment`, `dim_topic`, and `dim_threshold` (3 rows: 1%, 3%, 5%).

Relationships, all many-to-one from `fact_reviews`, single direction:
- `fact_reviews[date_key]` to `dim_date[date_key]`
- `fact_reviews[product_key]` to `dim_product[product_key]`
- `fact_reviews[sentiment_key]` to `dim_sentiment[sentiment_key]`
- `fact_reviews[topic_key]` to `dim_topic[topic_key]`

`dim_threshold` has **no relationship**. It only feeds the threshold slicer.

Fact columns for suspicious reviews: `is_suspicious_1pct`, `is_suspicious_3pct`, `is_suspicious_5pct` (1 = flagged, seed-42 Isolation Forest at that contamination; the sets are nested: 1% inside 3% inside 5%), and `anomaly_score` (lower = more anomalous). The old column `is_suspicious` no longer exists.

Setup notes:
- Locale for import: English (United States). Decimal columns (`anomaly_score`, `sentiment_confidence`, `price`, `amazon_avg_rating`, `sentiment_value`, `contamination`) as Decimal Number; keys, `helpful_vote`, `review_length`, `verified_purchase`, `rating_sentiment_mismatch` and the three `is_suspicious_*pct` columns as Whole Number.
- Mark `dim_date` as the date table (column `date`). Set `year`, `quarter` and `month` to "Don't summarize", `year_month` to Text, and sort `month_name` by `month`.
- Sort `dim_sentiment[sentiment_label]` as negative, neutral, positive, unknown, and `dim_topic[topic_name]` by review count.
- `dim_product[hair_group]` holds the sub-category. Add display names in Power Query: `unit` is Wigs and extensions, `accessory` is Accessories, `formulation` is Formulation, `tool` is Tools, `generic_hair_mention` is Generic hair mention.
- Reviews with no sentiment (79) or no topic (559) sit under `unknown` and `Unassigned`, so they stay in the fact table.
- After a re-export: Home, Refresh. Measures that referred to the old `is_suspicious` column must be rewritten as below.

## KPI definitions (DAX)

Sentiment shares use the reviews that have a sentiment label as the denominator (203,934 of 204,013). The topic share uses all reviews.

```
Reviews                 = COUNTROWS ( fact_reviews )
Reviews with Sentiment  = CALCULATE ( [Reviews], fact_reviews[sentiment_key] <> 0 )
Mean Rating             = AVERAGE ( fact_reviews[rating] )
Verified %              = AVERAGE ( fact_reviews[verified_purchase] )
Mean Helpful            = AVERAGE ( fact_reviews[helpful_vote] )

Positive % = DIVIDE ( CALCULATE ( [Reviews], dim_sentiment[sentiment_label] = "positive" ), [Reviews with Sentiment] )
Neutral %  = DIVIDE ( CALCULATE ( [Reviews], dim_sentiment[sentiment_label] = "neutral"  ), [Reviews with Sentiment] )
Negative % = DIVIDE ( CALCULATE ( [Reviews], dim_sentiment[sentiment_label] = "negative" ), [Reviews with Sentiment] )
Net Sentiment = AVERAGEX ( fact_reviews, RELATED ( dim_sentiment[sentiment_value] ) )   -- blanks (unknown) are ignored

Topic Share = DIVIDE ( [Reviews], CALCULATE ( [Reviews], REMOVEFILTERS ( dim_topic ) ) )

Hi-Rated Negative % =
    DIVIDE (
        CALCULATE ( [Reviews], fact_reviews[rating] >= 4, dim_sentiment[sentiment_label] = "negative" ),
        CALCULATE ( [Reviews], fact_reviews[rating] >= 4, fact_reviews[sentiment_key] <> 0 )
    )
Lo-Rated Positive % =
    DIVIDE (
        CALCULATE ( [Reviews], fact_reviews[rating] <= 2, dim_sentiment[sentiment_label] = "positive" ),
        CALCULATE ( [Reviews], fact_reviews[rating] <= 2, fact_reviews[sentiment_key] <> 0 )
    )
```

Threshold selector. The slicer on `dim_threshold[threshold_label]` is single select. If nothing is selected, the default is 1%.

```
Selected Threshold % = SELECTEDVALUE ( dim_threshold[threshold_pct], 1 )

Suspicious Reviews =
    SWITCH ( [Selected Threshold %],
        1, CALCULATE ( [Reviews], fact_reviews[is_suspicious_1pct] = 1 ),
        3, CALCULATE ( [Reviews], fact_reviews[is_suspicious_3pct] = 1 ),
        5, CALCULATE ( [Reviews], fact_reviews[is_suspicious_5pct] = 1 ) )
Suspicious %                 = DIVIDE ( [Suspicious Reviews], [Reviews] )

Mean Rating (excl. suspicious) =
    SWITCH ( [Selected Threshold %],
        1, CALCULATE ( [Mean Rating], fact_reviews[is_suspicious_1pct] = 0 ),
        3, CALCULATE ( [Mean Rating], fact_reviews[is_suspicious_3pct] = 0 ),
        5, CALCULATE ( [Mean Rating], fact_reviews[is_suspicious_5pct] = 0 ) )
Positive % (excl. suspicious)  = same pattern with [Positive %]
Negative % (excl. suspicious)  = same pattern with [Negative %]
Verified % (excl. suspicious)  = same pattern with [Verified %]
Mean Helpful (excl. suspicious) = same pattern with [Mean Helpful]

Change in Mean Rating      = [Mean Rating (excl. suspicious)] - [Mean Rating]
Change in Positive % (pp)  = ( [Positive % (excl. suspicious)] - [Positive %] ) * 100
Abs Change in Mean Rating  = ABS ( [Change in Mean Rating] )
```

## Pages

### 1. Overview
- Cards: Reviews, Mean Rating, Net Sentiment, Positive %, Neutral %, Negative %, Verified %.
- Slicers: year (`dim_date`), sub-category.
- Line: Reviews by year. Line: Mean Rating and Positive % by year (2010 onward, earlier years are too thin). Note on the page: 2023 ends on 9 September.

### 2. Sentiment and Topics (RQ1 / RQ2)
- Bar: Topic Share by topic (10 topics plus Unassigned).
- 100% stacked bar: sentiment mix by topic (negative = red, neutral = gray, positive = blue, as in the notebook's `SENTIMENT_COLORS`).
- Column: sentiment mix by sub-category.
- Tooltip page: topic top words (`docs/decisions/topic_model.md`; the full-model IDs and words are in `docs/results/step2_topic_interpretability.md`).

### 3. Rating vs Text (RQ3)
- Matrix: rating (rows) by sentiment (columns), row percent (1-star 57.6% negative, 5-star 87.4% positive).
- Cards: Hi-Rated Negative %, Lo-Rated Positive %.
- Table or bar by sub-category: Negative %, Mean Rating and Hi-Rated Negative %.
- Scatter: sub-categories (or products) with Mean Rating on one axis and Net Sentiment on the other.
- Line: Mean Rating and Net Sentiment by year.

### 4. Suspicious Reviews (RQ4)
- Slicer: threshold (1%, 3%, 5%), single select.
- Cards: Suspicious Reviews, Suspicious %.
- Table: KPI, all reviews, excluding suspicious reviews, change. Rows: Reviews, Mean Rating, Positive %, Negative %, Verified %, Mean Helpful.
- Column: Suspicious % by year and by sub-category.
- Product table (visual-level filter: Reviews at least 50): product title, sub-category, Reviews, Suspicious Reviews, Suspicious %, Mean Rating, Mean Rating (excl. suspicious), Change in Mean Rating. Top 10 by Abs Change in Mean Rating.
- Annotation text (static, not a measure): round-1 manual check, 21 of the 100 most anomalous reviews judged suspicious by one rater, against 10 of 100 random reviews (`docs/results/step3_manual_check.md`). This is not the precision of fake-review detection.

### 5. Method and Limits
- Static table: RoBERTa, nlptown and star rating against 200 human labels (accuracy, macro F1, re-weighted accuracy) from `docs/results/section_3_4_facts.md` and `docs/thesis/4.1-sentiment-analysis-results.md`.
- Text notes: RoBERTa finds 48.8% of truly negative reviews (so Negative % is probably an underestimate); topics 2, 3 and 7 overlap; one human rater; the suspicious set depends on the threshold and on the random seed; 2023 is a partial year.

## Scenario coverage (evaluation of the dashboard)

The six scenarios in `docs/results/dashboard_scenarios.md` must be answerable from these pages:

| Scenario | Page | Visual or measure used |
|---|---|---|
| 1. Largest topic and its negative share | Sentiment and Topics | Topic Share bar and sentiment mix by topic |
| 2. Positive share 2019 vs 2022 | Overview | Line of Positive % by year |
| 3. Sub-category with most negative text and its mean rating | Rating vs Text | Table by sub-category: Negative %, Mean Rating |
| 4. Share of 4 and 5 star reviews with negative text | Rating vs Text | Hi-Rated Negative % card and by sub-category |
| 5. Flagged counts at 1%, 3%, 5%; unverified share | Suspicious Reviews | Threshold slicer, Suspicious Reviews card, Verified % for the suspicious group |
| 6. Change in a product's mean rating at 5% | Suspicious Reviews | Product table with the threshold slicer |

Question 5 needs the verified share of the suspicious reviews only. Add a card `Verified % (suspicious only)` using the same SWITCH pattern with the flag column set to 1.

## Checks to run once the pages exist

Every number below comes from the data files and the results docs. The dashboard must reproduce it. Power BI displays a decimal comma in your locale; the values are the same.

**No slicers, nothing selected:**
- Reviews 204,013. Mean Rating 3.892. Positive % 61.03%. Neutral % 25.17%. Negative % 13.81%. Net Sentiment 0.472. Verified % 91.93%. Mean Helpful 0.940.
- Hi-Rated Negative % 1.01% (1,420 of 141,134). Lo-Rated Positive % 4.68% (2,115 of 45,227).
- Topic Share: Complaints & Regret 20.75% of all reviews (42,331); its Negative % is 32.0%. Shares are against 204,013 reviews, because the 559 Unassigned reviews are their own row. The 203,454-based table in `docs/results/step2_topics.md` gives 20.8%.

**Threshold selector** (values excluding the suspicious reviews at each threshold):

| Threshold | Suspicious Reviews | Suspicious % | Reviews (excl.) | Mean Rating (excl.) | Positive % (excl.) | Negative % (excl.) | Verified % (excl.) | Mean Helpful (excl.) |
|---|---|---|---|---|---|---|---|---|
| 1% | 2,041 | 1.00% | 201,972 | 3.894 | 61.00% | 13.82% | 92.49% | 0.855 |
| 3% | 6,121 | 3.00% | 197,892 | 3.897 | 60.93% | 13.84% | 93.34% | 0.763 |
| 5% | 10,201 | 5.00% | 193,812 | 3.903 | 60.89% | 13.78% | 93.87% | 0.699 |

**Sub-category and product:**
- Negative % and Mean Rating by sub-category: Accessories 10.6% and 4.02; Formulation 12.1% and 4.10; Generic hair mention 13.7% and 3.86; Tools 14.0% and 3.86; Wigs and extensions 18.3% and 3.64.
- Hi-Rated Negative % by sub-category: Accessories 0.80%; Formulation 1.31%; Generic hair mention 1.02%; Tools 0.89%; Wigs and extensions 1.02%.
- Product "Pantene Pro-V Truly Natural Hair Co-Wash Conditioner 22.8 Fl Oz" (ASIN B00B1O8AYC) at 5%: Mean Rating 4.370, Mean Rating (excl. suspicious) 4.615, Change +0.246, 21 of 73 reviews suspicious.

## Honest limits to keep visible

- The dashboard shows RoBERTa sentiment, the model chosen for its independence from ratings, not nlptown (which was only run on 200 reviews).
- Excluding suspicious reviews changes the headline KPIs very little (mean rating +0.0015 at 1%, +0.0110 at 5%). Show the table as it is. A change is not an improvement in accuracy.
- The flag is an unsupervised anomaly score. It does not confirm that any review is fraudulent. The exact flagged set depends on the threshold and on the random seed (`docs/results/step3_thresholds.md`).
- The manual check covers the 100 most anomalous reviews only, with one rater (`docs/results/step3_manual_check.md`).
