# Power BI build guide (pages 1, 3, 4, 5)

Written for the author, who is building the report by hand. Page 2 (Sentiment and Topics) is the model: the same steps apply to every visual. Layout and measure definitions: `docs/decisions/dashboard_design.md`. Numbers to check against: the same file, section "Checks to run once the pages exist".

## Rules that apply to every visual

1. **Where the fields are.** Columns are in the table lists (`dim_date`, `dim_product`, ...). Measures are in `fact_reviews`, inside the folders **Core**, **Sentiment**, **Rating vs Text** and **Suspicious**. If you cannot find one, type its name in the search box at the top of the Data pane.
2. **Add a visual:** click an empty spot on the page, then click the chart icon in the Visualizations pane. Then drag fields from the Data pane into the wells below the icons.
3. **Wells.** Bar chart (horizontal): category in **Y-axis**, measure in **X-axis**. Column chart (vertical) and line chart: category in **X-axis**, measure in **Y-axis**. A field in **Legend** splits the bars into colours.
4. **Sentiment colours** (Format visual, Visual, Bars or Columns, Colors): negative `#e34948`, neutral `#898781`, positive `#2a78d6`, unknown `#d0d0d0`.
5. **Filter a visual:** select it, then use the **Filters** pane, "Filters on this visual".
6. **Save with Ctrl+S** after each page. Add a page with the + at the bottom.
7. **Check the numbers** after each page against the list below. If a number differs, send me a screenshot with the page name.

## Page 1: Overview

| Visual | Chart type | Fields |
|---|---|---|
| 7 headline numbers | Card (one per measure) | Reviews, Mean Rating, Net Sentiment, Positive %, Neutral %, Negative %, Verified % |
| Filters for the reader | Slicer (two) | `dim_date[year]`, `dim_product[hair_group]` |
| Reviews per year | Line chart | X-axis `dim_date[year]`, Y-axis Reviews |
| Rating and positive share per year | Line chart | X-axis `dim_date[year]`, Y-axis Mean Rating and Positive % |
| Note | Text box | "2023 ends on 9 September" |

Steps for the second line chart: put Mean Rating and Positive % in the Y-axis, then in the Filters pane drag `dim_date[year]` into "Filters on this visual", choose "Advanced filtering", set "is greater than or equal to" 2010. Positive % is a share (0 to 100%) and Mean Rating is 1 to 5, so put Positive % on the secondary axis (Format visual, Y axis, "Secondary" on) or the lines will not be comparable.

**Check (no slicer selected):** Reviews 204,013; Mean Rating 3.892; Net Sentiment 0.472; Positive 61.03%; Neutral 25.17%; Negative 13.81%; Verified 91.93%. Scenario 2: Positive % in 2019 is 65.4%, in 2022 51.7%.

## Page 2: Sentiment and Topics

Already built. Final state: Topic Share bar by topic (data labels on), 100% stacked bar of Reviews by topic and sentiment, 100% stacked column of Reviews by `hair_group` and sentiment, with the colours above.

## Page 3: Rating vs Text

| Visual | Chart type | Fields |
|---|---|---|
| Star rating against text sentiment | Matrix | Rows `fact_reviews[rating]`, Columns `dim_sentiment[sentiment_label]`, Values Reviews |
| 2 cards | Card | Hi-Rated Negative %, Lo-Rated Positive % |
| By sub-category | Table | `dim_product[hair_group]`, Negative %, Mean Rating, Hi-Rated Negative % |
| Rating against sentiment per sub-category | Scatter chart | Values `dim_product[hair_group]`, X-axis Mean Rating, Y-axis Net Sentiment |
| Trend | Line chart | X-axis `dim_date[year]`, Y-axis Mean Rating, Secondary Y-axis Net Sentiment |

Matrix: in the Values well click the arrow next to Reviews and choose "Show value as", then "Percent of row total". Each row then adds up to 100%. Put `rating` in Rows as a field, not as a sum: in the Data pane, select `rating` and set Summarization to "Don't summarize" if it shows a Σ.

Scatter: if you see only one dot, `hair_group` is in the wrong well. It goes in **Values** (called "Details" in some versions).

Line chart: Net Sentiment runs from -1 to 1 and Mean Rating from 1 to 5, so use the secondary Y-axis for Net Sentiment.

**Check:** matrix row 1 star has 57.6% negative, row 5 stars has 87.4% positive. Hi-Rated Negative 1.01%; Lo-Rated Positive 4.68%. Table (Negative %, Mean Rating, Hi-Rated Negative %): Wigs and extensions 18.3%, 3.64, 1.02%; Accessories 10.6%, 4.02, 0.80%; Formulation 12.1%, 4.10, 1.31%; Generic hair mention 13.7%, 3.86, 1.02%; Tools 14.0%, 3.86, 0.89%. (Scenarios 3 and 4.)

## Page 4: Suspicious Reviews

| Visual | Chart type | Fields |
|---|---|---|
| Threshold selector | Slicer | `dim_threshold[threshold_label]` |
| 3 cards | Card | Suspicious Reviews, Suspicious %, Verified % (suspicious only) |
| KPI comparison | Table | Reviews, Reviews (excl. suspicious), Mean Rating, Mean Rating (excl. suspicious), Change in Mean Rating, Positive %, Positive % (excl. suspicious), Negative %, Negative % (excl. suspicious), Verified %, Verified % (excl. suspicious), Mean Helpful, Mean Helpful (excl. suspicious) |
| Suspicious % by year | Column chart | X-axis `dim_date[year]`, Y-axis Suspicious % |
| Suspicious % by sub-category | Column chart | X-axis `dim_product[hair_group]`, Y-axis Suspicious % |
| Products | Table | `dim_product[product_title]`, `hair_group`, Reviews, Suspicious Reviews, Suspicious %, Mean Rating, Mean Rating (excl. suspicious), Change in Mean Rating |
| Note | Text box | "Round-1 manual check: 21 of the top 100 most anomalous reviews judged suspicious by one rater, against 10 of 100 random reviews. This is not the precision of fake-review detection." |

Slicer: select it, then Format visual, Slicer settings, Options, Style = Tile; Selection, turn **Single select** on. Click 1% to start.

KPI table: a table of measures only shows one row. That is what you want. Then use "Format visual, Values" to rename the columns if you like.

Product table filters (Filters on this visual):
1. Drag the measure **Reviews** into the filter box, choose "Advanced filtering", "is greater than or equal to" 50, click Apply filter.
2. Drag `dim_product[product_title]` into the filter box, set Filter type to **Top N**, Show items **Top** 10, and drag the measure **Abs Change in Mean Rating** into "By value". Click Apply filter.

**Check (threshold 1%):** Suspicious Reviews 2,041; Suspicious % 1.00%; Verified % (suspicious only) 36.1%, so 63.9% unverified (scenario 5). KPI table at 1%: Reviews (excl.) 201,972; Mean Rating (excl.) 3.894; Positive % (excl.) 61.00%; Negative % (excl.) 13.82%; Verified % (excl.) 92.49%; Mean Helpful (excl.) 0.855. At 3%: 6,121 and 197,892; at 5%: 10,201 and 193,812. Scenario 6: at 5%, "Pantene Pro-V Truly Natural Hair Co-Wash Conditioner 22.8 Fl Oz" has Mean Rating 4.370, excl. 4.615, change +0.246.

## Page 5: Method and Limits

Text boxes only, plus one small table you type in (Insert, Text box). Take the numbers from `docs/results/section_3_4_facts.md` and `docs/thesis/4.1-sentiment-analysis-results.md`; type only what is written there.

Text to include (limits):
- RoBERTa finds 48.8% of truly negative reviews, so Negative % is probably an underestimate.
- Topics 2, 3 and 7 overlap.
- There was one human rater.
- The suspicious set depends on the threshold and on the random seed.
- 2023 is a partial year (ends on 9 September).
- The flag is a statistical anomaly score. It does not confirm that a review is fraudulent.

## After all pages

1. Take one screenshot per page for the thesis.
2. Run the six scenarios in `docs/results/dashboard_scenarios.md` and fill in its last five columns (answered, which page, number of clicks, answer given, matches key).
