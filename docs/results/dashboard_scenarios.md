# Dashboard Evaluation Scenarios (business value of the dashboard)

Answers the supervisor's request to say how the actual business value of the dashboard is assessed. The assessment is a scenario test: managerial questions that the finished dashboard should answer, with the answer known from the data. The columns "answered?", "which page?" and "number of clicks?" are empty and are filled in once the dashboard is built. The dashboard itself is not built yet.

Terminology: "suspicious" is the model output (statistical anomaly, not confirmed fraud).

## 1. Method (proposal for the author to adopt or change)

- **Tasks:** the six questions in section 2, covering RQ2 (how NLP results are modeled and visualized to support decisions), RQ3 (text sentiment against ratings) and RQ4 (suspicious reviews).
- **Procedure:** start on the Overview page with no filter set. Find the answer in the dashboard, write it down, and note the page and the number of clicks.
- **What counts as a click:** one page change, one slicer or filter selection, or one drill action. Hovering to see a tooltip does not count. Reading the answer from a card that is already visible counts as zero clicks.
- **Measures:** (1) answered or not, (2) answer matches the answer key or not, (3) page used, (4) number of clicks. Time is optional.
- **Success rule (proposal):** a question counts as supported if it is answered correctly within 3 clicks.
- **Who tests:** the author built the dashboard, so the author's results show that the answers are reachable, not that a new user finds them. One or two people who did not build the dashboard should run the same tasks. Report the number of testers.
- **Limits to state:** six questions, very few testers, no comparison with the previous way of working (rating-only reports).

## 2. Scenarios

| # | RQ | Managerial question | What the dashboard must show | Expected page | Answer key (from the data) | Answered? | Which page? | Number of clicks? | Answer given | Matches key? |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | RQ2 | Which topic has the largest share of reviews, and how many of its reviews have negative text sentiment? | Share of reviews and negative share by topic | Sentiment and Topics | Complaints & Regret: 42,331 reviews, 20.7% of all 204,013 reviews (20.8% of the 203,454 reviews with a topic); 32.0% of its reviews have negative text sentiment | | | | | |
| 2 | RQ2 | How did the share of positive text sentiment change between 2019 and 2022? | Positive share by year | Overview or Sentiment and Topics | 65.4% in 2019 and 51.7% in 2022: a change of -13.7 percentage points | | | | | |
| 3 | RQ3 | Which sub-category has the highest share of negative text sentiment, and is its mean star rating also low? | Negative share and mean rating by sub-category | Rating vs Text | Wigs and extensions: 18.3% negative; its mean rating is 3.64 (overall 3.89); it also has the lowest mean rating of the five sub-categories: yes | | | | | |
| 4 | RQ3 | Among reviews with 4 or 5 stars, what share has negative text sentiment, overall and in the sub-category where it is highest? | Share of 4 and 5 star reviews with negative text, overall and by sub-category | Rating vs Text | Overall 1.01% (1,420 of 141,134); highest in Formulation at 1.31% | | | | | |
| 5 | RQ4 | How many reviews are flagged as suspicious at 1%, 3% and 5%, and what share of the 1% group are unverified purchases? | Flagged count by threshold (threshold selector); verified share of flagged reviews | Suspicious Reviews | 2,041 at 1%, 6,121 at 3%, 10,201 at 5%; 63.9% of the 1% flagged reviews are unverified purchases | | | | | |
| 6 | RQ4 | At the 5% threshold, how much does the mean rating of "Pantene Pro-V Truly Natural Hair Co-Wash Conditioner 22.8 Fl Oz" (ASIN B00B1O8AYC) change when suspicious reviews are excluded? | Product table with mean rating for all reviews and excluding flagged reviews, with a threshold selector | Suspicious Reviews | Mean rating 4.370 (all 73 reviews) to 4.615 (52 reviews), a change of +0.246 stars; 21 of 73 reviews are flagged at 5% | | | | | |

## 3. How the answer key was computed

- **Source:** the star schema files in `data/star_schema/` (`fact_reviews.csv` and the dimension tables) for questions 1 to 4 and the verified share in question 5; the flagged counts and the product values come from `docs/results/step3_thresholds.md` and `docs/results/step3_kpi_impact.md` (Isolation Forest, seed 42). Code: notebook section "STEP 6, supervisor feedback", cell "dashboard scenarios".
- **Shares of sentiment** (questions 1 to 4) use the reviews that have a RoBERTa label as the denominator (203,934 of 204,013). **The topic share** (question 1) uses all 204,013 reviews as the denominator; 559 reviews have no topic ("Unassigned").
- **Question 1:** the second largest topic is Hair Texture & Feel with 16.0% of reviews.
- **Question 2:** the review counts are 29,704 in 2019 and 18,510 in 2022.
- **Question 3:** mean ratings and negative shares of all five sub-categories: Accessories 10.6% negative, mean rating 4.02; Formulation 12.1% negative, mean rating 4.10; Generic hair mention 13.7% negative, mean rating 3.86; Tools 14.0% negative, mean rating 3.86; Wigs and extensions 18.3% negative, mean rating 3.64. In this data the sub-category with the most negative text is also the one with the lowest mean rating, so rating and text point the same way here.
- **Question 4:** share of 4 and 5 star reviews with negative text by sub-category: Accessories 0.80%; Formulation 1.31%; Generic hair mention 1.02%; Tools 0.89%; Wigs and extensions 1.02%. This is the rating-text mismatch measure; it is small in every sub-category.
- **Question 5:** the verified share is of the 2,041 reviews flagged at 1%. The count at 1% from the star schema is 2,041.
- **Question 6:** the product is the one with the largest change in mean rating at 5% among products with at least 50 reviews. At 1% the product with the largest change is "Rated Green - Hibiscus Moisturizing Scalp Pack - Tube - 6.76 fl. oz. C" (ASIN B083PXJBVY): mean rating 4.514 to 4.608 (+0.094; 5 of 107 reviews flagged). A change in a mean rating is not an improvement in accuracy.

## 4. What the dashboard needs for these scenarios (links to the dashboard plan)

- Threshold selector (1%, 3%, 5%) that drives the flagged counts, the "excluding suspicious" measures and the product table (questions 5 and 6).
- A product table with mean rating for all reviews and excluding flagged reviews, flagged count, and a sub-category column (question 6).
- Negative share and mean rating by sub-category (question 3) and the share of 4 and 5 star reviews with negative text by sub-category (question 4).
- These are planned in `docs/decisions/dashboard_design.md`.

## 5. What will be reported after testing

Per tester and per question: answered (yes or no), correct (yes or no), page, clicks. Summary: number of questions answered correctly within 3 clicks, median clicks, and any question that was not answered. The table in section 2 is the record.
