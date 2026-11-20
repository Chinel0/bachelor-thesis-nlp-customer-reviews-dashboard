# Decision: Power BI Dashboard Design (RQ-driven layout)

**Date:** 2026-11-09
**Status:** Planned, not built. The `.pbix` has to be built in Power BI Desktop. This doc gives the page layout, data model and DAX so the build is mechanical.

## Decision

One page per research question, plus an overview and a method page. Each page answers one RQ, so the dashboard maps onto Chapter 4 and onto RQ2 ("how are NLP results modeled and visualized in a BI dashboard").

| Page | RQ | Question the page answers |
|---|---|---|
| 1. Overview | RQ2 | What are the headline KPIs, and how do they change by period, sub-category and flagged status? |
| 2. Sentiment and Topics | RQ1 / RQ2 | What do customers talk about, and how do they feel about each theme? |
| 3. Rating vs Text | RQ3 | Does text sentiment add information the star rating hides? |
| 4. Suspicious Reviews | RQ4 | Who is flagged, and what changes when flagged reviews are excluded? |
| 5. Method and Limits | all | How accurate are the models? What should a reader not over-trust? |

## Data model

Source: `data/star_schema/*.csv` (built by the Step 4 cells in `Customer_Review.ipynb`).

Relationships, all many-to-one from `fact_reviews`, single direction:
- `fact_reviews[date_key]` to `dim_date[date_key]`
- `fact_reviews[product_key]` to `dim_product[product_key]`
- `fact_reviews[sentiment_key]` to `dim_sentiment[sentiment_key]`
- `fact_reviews[topic_key]` to `dim_topic[topic_key]`

Setup notes:
- Mark `dim_date` as the date table (column `date`).
- Sort `dim_sentiment[sentiment_label]` as negative, neutral, positive, unknown, and `dim_topic[topic_name]` by review count.
- `dim_product[hair_group]` holds the sub-category. Add display names in Power Query: `unit` is Wigs/Extensions, `accessory` is Accessory, `formulation` is Formulation, `tool` is Tools, `generic_hair_mention` is Generic hair mention (matches Table 3.1).
- Import `is_suspicious` as a whole number. Add a display column "Flag status" (`0` is "Not flagged", `1` is "Flagged").
- Reviews with no sentiment (79) or no topic (559) sit under `unknown` and `Unassigned`, so they stay in the fact table.

## KPI definitions (DAX)

```
Reviews         = COUNTROWS ( fact_reviews )
Mean Rating     = AVERAGE ( fact_reviews[rating] )
Verified %      = AVERAGE ( fact_reviews[verified_purchase] )
Mean Helpful    = AVERAGE ( fact_reviews[helpful_vote] )

Positive %      = DIVIDE ( CALCULATE ( [Reviews], dim_sentiment[sentiment_label] = "positive" ), [Reviews] )
Negative %      = DIVIDE ( CALCULATE ( [Reviews], dim_sentiment[sentiment_label] = "negative" ), [Reviews] )
Net Sentiment   = AVERAGEX ( fact_reviews, RELATED ( dim_sentiment[sentiment_value] ) )   -- blanks (unknown) are ignored

Topic Share     = DIVIDE ( [Reviews], CALCULATE ( [Reviews], REMOVEFILTERS ( dim_topic ) ) )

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

Flagged Reviews = CALCULATE ( [Reviews], fact_reviews[is_suspicious] = 1 )
Flagged %       = DIVIDE ( [Flagged Reviews], [Reviews] )

Mean Rating (excl. flagged) = CALCULATE ( [Mean Rating], fact_reviews[is_suspicious] = 0 )
Positive % (excl. flagged)  = CALCULATE ( [Positive %],  fact_reviews[is_suspicious] = 0 )
Verified % (excl. flagged)  = CALCULATE ( [Verified %],  fact_reviews[is_suspicious] = 0 )
Mean Helpful (excl. flagged) = CALCULATE ( [Mean Helpful], fact_reviews[is_suspicious] = 0 )
```

Denominator choice: `Positive %` and `Negative %` divide by all reviews (204,013), so they match the Step 3 KPI table (61.00%, 13.80%). The 79 no-sentiment reviews count as neither. Step 1 reports 61.0% over 203,934 reviews. The two differ by 0.03 percentage points.

## Pages

### 1. Overview
- Cards: Reviews, Mean Rating, Net Sentiment, Positive %, Negative %, Verified %, Flagged %.
- Slicers: year (`dim_date`), sub-category, Flag status.
- Line: Reviews by year. Line: Mean Rating and Positive % by year (2010 onward, earlier years are too thin).

### 2. Sentiment and Topics (RQ1 / RQ2)
- Bar: Topic Share by topic (10 topics).
- 100% stacked bar: sentiment mix by topic (negative = red, neutral = gray, positive = blue, as in the notebook's `SENTIMENT_COLORS`).
- Column: sentiment mix by sub-category.
- Tooltip page: topic top words (from `docs/decisions/topic_model.md`).

### 3. Rating vs Text (RQ3)
- Matrix: rating (rows) by sentiment (columns), row percent. This is the cross-tab from the notebook (1-star 57.6% negative, 5-star 87.4% positive).
- Cards: Hi-Rated Negative %, Lo-Rated Positive %.
- Scatter: products (or sub-categories) with Mean Rating on one axis and Net Sentiment on the other. Gap between the two is the RQ3 story.
- Line: Mean Rating vs Net Sentiment by year.

### 4. Suspicious Reviews (RQ4)
- Cards: Flagged Reviews, Flagged %.
- Table: KPI, all reviews, excluding flagged, change. Rows: Mean Rating, Positive %, Verified %, Mean Helpful.
- Column: flagged share by year and by sub-category.
- Annotation text: manual check result (21 of 100 flagged judged suspicious by one rater vs 10 of 100 random; round 1; see docs/results/step3_manual_check.md). Static text, not a measure.

### 5. Method and Limits
- Static table: RoBERTa, nlptown and star rating vs 200 human labels (accuracy, macro F1, re-weighted accuracy) from `docs/results/section_3_4_facts.md`.
- Text notes: RoBERTa finds 48.8% of truly negative reviews (so Negative % is probably an underestimate); topics 2, 3 and 7 overlap; one human labeler; 2023 is a partial year (to 2023-09-09).

## Checks to run once the pages exist

Every number below is already verified in the repo docs. The dashboard must reproduce it, with no slicers applied:
- Reviews 204,013. Mean Rating 3.892. Positive % 61.00%. Negative % 13.80%. Verified % 91.93%. Mean Helpful 0.940. Flagged Reviews 2,041.
- With Flag status = Not flagged: 201,972 reviews, Mean Rating 3.894, Positive % 60.97%, Verified % 92.49%, Mean Helpful 0.855.
- Hi-Rated Negative % 1.01%. Lo-Rated Positive % 4.68%.
- Topic Share: Complaints & Regret 20.8% of all reviews (note: 559 `Unassigned` reviews show as their own row, so shares against 204,013 differ slightly from the 203,454-based table in `docs/results/step2_topics.md`).

## Honest limits to keep visible

- The dashboard shows RoBERTa sentiment, the independent model, not nlptown (which was only run on 200 reviews).
- Excluding flagged reviews barely moves the headline KPIs. Show the table as it is. Do not frame the toggle as a large effect.
- The flag is an unsupervised anomaly score checked against a 200-review manual sample. It does not confirm that any review is fraudulent.
