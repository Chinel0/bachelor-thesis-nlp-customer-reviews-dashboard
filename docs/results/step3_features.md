# Step 3: Feature Check and Feature Table (RQ4, suspicious review detection)

Answers the supervisor's request: before using the Isolation Forest, verify that the dataset contains the needed information (reviewer activity, verified purchase, timestamps) and explain how each feature is constructed and why it may indicate suspicious behavior. All numbers are recomputed from `data/processed/hair_care_reviews_clean.csv` and `data/processed/suspicious_review_features.csv` (204,013 reviews). Code: notebook section "STEP 6, supervisor feedback", cell "feature check".

Terminology: the Isolation Forest finds statistical anomalies. Reviews it flags are called "suspicious". Nothing here confirms that any review is fraudulent.

## 1. Data availability check

| Column | Present | Type | Missing | Notes |
|---|---|---|---|---|
| `user_id` | yes | text | 0 (0.00%) | 192,129 distinct reviewers |
| `verified_purchase` | yes | boolean | 0 (0.00%) | True for 187,545 reviews (91.93%) |
| `timestamp` | yes | integer, milliseconds since 1970 | 0 (0.00%) | 2004-07-16 to 2023-09-09; 83.0% of values have a non-zero millisecond part |
| `helpful_vote` | yes | integer | 0 (0.00%) | 54,837 reviews (26.88%) have at least one vote; maximum 519 |
| `rating` | yes | whole stars | 0 (0.00%) | values 1, 2, 3, 4, 5 |
| `parent_asin` | yes | text | 0 (0.00%) | 41,474 distinct products |
| `text` | yes | text | 79 (0.039%) | a further 277 reviews are empty or blank (356 in total, 0.17%) |

Result: all seven columns the features need are present and complete, except `text` (79 missing). The 79 reviews without text have no sentiment prediction, so their `rating_sentiment_mismatch` is 0.

What the dataset does not contain: account creation date, purchase history outside this product subset, reviews in other categories, IP or device information, time of day beyond the timestamp, and seller or promotion information. Reviewer activity is therefore measured only inside this hair-care subset of 204,013 reviews.

Common construction for all features:
- Calendar day = UTC date of `timestamp` (`pd.to_datetime(timestamp, unit="ms").dt.date`).
- The nine model inputs are standardized with `StandardScaler` (mean 0, standard deviation 1) before the Isolation Forest is fitted.
- `row_id` is the row position in `hair_care_reviews_clean.csv`.

## 2. Feature table

"Default" is the value a review would have if it showed no signal of that kind. "Non-default" is the share of reviews with a different value. Because some features are non-default for most reviews, a stricter threshold is also given.

| # | Feature | Exact construction | Why it may indicate suspicious behavior | Literature basis | Share with non-default value |
|---|---|---|---|---|---|
| 1 | `verified_purchase` | Amazon flag `verified_purchase` cast to 0/1. Default 1 (verified). | A review without a recorded purchase can be written without having bought the product. Many genuine reviews are also unverified. | None found in the sources checked. | Unverified (0): 16,468 (8.07%) |
| 2 | `max_jaccard_same_product` | Per review, the set of unique cleaned tokens (`clean_tokens`: lemmas, lower case, stopwords removed except negations, punctuation removed). Only reviews with at least 5 tokens are eligible (153,284 reviews, 75.1%). Within each product (`parent_asin`) all pairs of eligible reviews are compared with Jaccard similarity = size of intersection divided by size of union. The feature is the maximum over all other eligible reviews of the same product. Default 0.0 (not eligible, or no other eligible review in the product). | Copied or templated text across reviews of one product is a typical sign of spam. | Jindal & Liu (2008) found many duplicate and near-duplicate reviews on Amazon and treated them as almost certainly spam. They detected them with 2-gram shingles and a similarity of at least 90%. This thesis uses token sets and a continuous value instead. | Greater than 0: 129,480 (63.47%). At least 0.5: 1,304 (0.64%). At least 0.8: 117 (0.057%) |
| 3 | `product_day_burst_count` | Number of reviews, including the review itself, with the same `parent_asin` and the same calendar day. Default 1. | Many reviews for one product on one day can be a coordinated campaign. | Fei et al. (2013) use bursts of reviews to detect review spammers and note that a burst can come from sudden popularity or from a spam attack. The same-day count used here is a simpler proxy. | Greater than 1: 19,783 (9.70%). At least 5: 1,057 (0.52%). Maximum 11 |
| 4 | `reviews_by_user` | Number of reviews in this dataset with the same `user_id`, including the review itself. Default 1. | An account that produces many reviews may be a professional or seller-linked reviewer. It may also be an enthusiastic genuine customer. | Reviewer-centric features are part of Jindal & Liu (2008). A feature that simply counts a reviewer's reviews was not verified in the sources checked. | Greater than 1: 20,392 (10.00%). At least 5: 2,454 (1.20%). Maximum 75 |
| 5 | `user_day_burst_count` | Number of reviews by the same `user_id` on the same calendar day, including the review itself. Default 1. | Several reviews by one account on one day can indicate batch posting. | None verified. Mukherjee et al. (2013) is cited in secondary sources for a maximum-reviews-per-day feature, but the full text could not be accessed (see section 4). | Greater than 1: 3,764 (1.84%). At least 3: 346 (0.170%). Maximum 9 |
| 6 | `review_length` | Number of whitespace-separated words in the raw review text (column `review_length`; equal to `len(text.split())` in all 20,000 reviews checked; 0 for the 79 reviews without text). No default. | Very short generic texts or unusually long promotional texts can both be atypical. | Jindal & Liu (2008) use the length of the review body as a review-centric feature, because longer reviews attract more attention and a spammer might exploit this. | Not applicable (continuous). Mean 31.9, median 19, 95th percentile 101, maximum 1619. At most 3 words: 19,397 (9.51%). At least 100 words: 10,540 (5.17%) |
| 7 | `helpful_vote` | Amazon helpful-vote count at collection time, used as is. Default 0. | Unusual vote counts can reflect vote manipulation, but also quality and the age of the review. The direction is ambiguous. | Jindal & Liu (2008) use feedback (helpful-vote) features. | Greater than 0: 54,837 (26.88%). At least 5: 9,008 (4.42%). Maximum 519 |
| 8 | `rating_sentiment_mismatch` | 1 if (rating at least 4 and RoBERTa label negative) or (rating at most 2 and RoBERTa label positive), otherwise 0. Reviews without a prediction (79) get 0. Default 0. | A rating that contradicts the text of the review can indicate a careless or deliberately misleading rating. It can also be a data error or a model error. | Jindal & Liu (2008) discuss that a spammer may give a rating that conflicts with the content of the review, and that sentiment classification could be used to assign a rating from the text. | Equal to 1: 3,535 (1.73%) |
| 9 | `abs_rating_deviation` | Absolute value of (rating minus the mean rating of that product over all its reviews in this dataset, including the review itself). Stored first as the signed value `rating_deviation_from_product_avg`. Default 0. | A rating far from the product's own average is an outlier. Genuine reviewers can also disagree with the majority. | Jindal & Liu (2008) use the rating of a review and its deviation from the product rating (their features F17 and F18). They state that a high deviation is a necessary but not a sufficient condition for a harmful spam review. | Greater than 0: 170,150 (83.40%). At least 2 stars: 26,874 (13.17%). Mean 0.906, maximum 3.88 |

## 3. Features that are weak because of the data

1. **Reviewer activity (features 4 and 5) is thin.** 183,621 of 192,129 reviewers (95.6%) wrote exactly one review in this subset. Those reviewers account for 90.0% of all reviews. Only 278 reviewers wrote five or more reviews (maximum 75). Only 1.84% of reviews have another review by the same user on the same day.
2. **Near-duplicate similarity (feature 2) is only informative at high values.** It is greater than 0 for 63.47% of reviews, because almost any two short reviews of one product share a word. At least 0.8 applies to 117 reviews. In addition, 18,371 of the 153,284 eligible reviews (12.0%) are the only eligible review of their product, so their value is 0 by construction. Copies across different products or by the same reviewer are not detected, because comparison is within one product only.
3. **Rating deviation (feature 9) is unstable for small products.** 33,236 of 41,474 products have fewer than 5 reviews in the dataset; they hold 55,547 reviews (27.2%). 19,446 products have exactly one review, and that review gets a deviation of exactly 0. The product average also includes the review itself.
4. **Helpful votes (feature 7) depend on the age of the review.** Mean votes per review by year: 2015 1.115, 2016 1.284, 2017 1.250, 2018 1.316, 2019 1.181, 2020 0.839, 2021 0.592, 2022 0.447, 2023 0.312. Older reviews had more time to collect votes. The feature is not adjusted for age.
5. **Rating-sentiment mismatch (feature 8) inherits errors from the sentiment model.** In the 200-review labeled sample (Section 4.1), RoBERTa predicted positive for 10 of the 80 reviews with 1 or 2 stars; the rater labeled 6 of them negative, 4 neutral and none positive. So many mismatch flags in the low-rating direction are likely model errors.
6. **Burst features (feature 3) cannot separate spam from popularity.** A same-day count only measures concentration in time. It does not know about promotions or product launches.
7. **Redundancy.** The strongest Spearman correlations between features are: `max_jaccard_same_product` and `review_length` 0.45; `reviews_by_user` and `user_day_burst_count` 0.41; `review_length` and `helpful_vote` 0.27. The largest absolute correlation between any two features is 0.45, so no feature is a near copy of another.

## 4. Literature checked (what was and was not verified)

- **Jindal & Liu (2008), "Opinion Spam and Analysis", WSDM.** Read in full text. Verified: duplicate and near-duplicate detection with 2-gram shingles and a similarity of at least 90%; review-centric features including body length (F5), rating (F17), rating deviation (F18) and feedback counts; the statement that a high rating deviation is necessary but not sufficient for a harmful spam review; the remark that sentiment classification could assign a rating from the text.
- **Fei et al. (2013), "Exploiting Burstiness in Reviews for Review Spammer Detection", ICWSM.** Read in full text. Verified: bursts of reviews can be due to sudden popularity of products or to spam attacks, and reviewers in a burst are often related.
- **Mukherjee et al. (2013), "What Yelp Fake Review Filter Might Be Doing?", ICWSM.** The publisher's site blocked automated download, so the full text was not read. Only secondary descriptions were seen: behavioral features were found more informative than linguistic ones, and a maximum-number-of-reviews-per-day feature is mentioned. No specific feature is attributed to this paper in the table. Check the full text before citing it for individual features.
- **Verified purchase** and **same-user same-day counts:** no source verified.

Reference details (from the papers themselves): Jindal, N., & Liu, B. (2008). Opinion spam and analysis. WSDM 2008. Fei, G., Mukherjee, A., Liu, B., Hsu, M., Castellanos, M., & Ghosh, R. (2013). Exploiting burstiness in reviews for review spammer detection. ICWSM 2013 (Vol. 7, pp. 175-184). Mukherjee, A., Venkataraman, V., Liu, B., & Glance, N. (2013). What Yelp fake review filter might be doing? ICWSM 2013 (Vol. 7, pp. 409-418).

## 5. Source

- Notebook: Step 3 cells (feature construction, `Customer_Review.ipynb`, cells 90 to 102) and the section "STEP 6, supervisor feedback".
- Earlier counts for the same features: `docs/results/step3_suspicious_reviews.md`, section 3a. The numbers agree (for example 153,284 eligible reviews, 117 reviews with similarity at least 0.8, 1,057 reviews in a burst of 5 or more, 20,392 reviews by repeat reviewers, 346 in a same-day user burst of 3 or more, 3,535 mismatches).
