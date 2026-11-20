# Step 2: Topic Interpretability (rating file and topic facts)

Answers the supervisor's request to say how topic interpretability is assessed. The assessment is a rating by the author of each of the 10 NMF topics from its top words and five representative reviews. This file documents how the rating file was built and the facts known before rating. The ratings themselves are not in yet.

## 1. What the author does

File to fill in: `data/processed/topic_interpretability_to_rate.csv` (semicolon-delimited, UTF-8 with BOM, opens in Excel). One row per topic. Columns:

| Column | Content |
|---|---|
| `topic_id` | 0 to 9 (model output) |
| `top_10_words` | the 10 highest-weighted words of the topic |
| `review_1` to `review_5` | the five representative reviews (see section 2) |
| `interpretability_1to3` | **to fill in**: 1, 2 or 3 |
| `my_topic_name` | **to fill in**: the name you would give the topic from the words and reviews alone |
| `comment` | **to fill in**: free text (for example "overlaps with topic 3") |

Rating scale for `interpretability_1to3` (define it before rating, so it can be reported):
- **1**: not interpretable. The words and reviews do not share a theme, or the theme is only a style of writing.
- **2**: partly interpretable. A theme is visible but mixed with another theme, or it overlaps strongly with another topic.
- **3**: clearly interpretable. One theme, easy to name, and the reviews fit it.

The file does not contain the current topic names, so that the new names are given blind to them. The author gave the current names earlier, so the blindness is partial (memory of the earlier names). The reference file `data/processed/topic_interpretability_reference.csv` holds the review ids, weights and the current names. It is a key and should not be opened before rating. If the file `topic_interpretability_to_rate.csv` exists, the notebook never overwrites it.

## 2. How the file was built

- **Model:** the Step 2 NMF model, refitted with the same settings: `TfidfVectorizer(max_df=0.5, min_df=5)` on the cleaned tokens, `NMF(n_components=10, random_state=42, max_iter=300)`, 203,454 reviews, TF-IDF matrix 203,454 by 10,092.
- **Check:** the refitted model assigns every one of the 203,454 reviews to the same topic as the saved file `reviews_topics.csv`: True.
- **Top words:** the 10 words with the highest weight in the topic.
- **Representative reviews:** among the reviews assigned to the topic, those with the highest topic weight (the weight of the topic in the review's NMF row). Reviews with fewer than 8 cleaned tokens are skipped, because very short reviews get the highest weights and say little. Reviews with identical text (after lower-casing and collapsing whitespace) are counted once. Five reviews per topic.
- **Display:** HTML tags and video placeholders are removed, whitespace is collapsed and texts are cut at 600 characters (marked `[...]`). The original text is in `hair_care_reviews_clean.csv`. Some texts contain a replacement character (�) that comes from the source encoding.

## 3. Topic facts

| Topic | Reviews assigned | Top 10 words | Eligible reviews (at least 8 tokens) | Topic weight of the five selected | Cleaned tokens of the five selected |
|---|---|---|---|---|---|
| 0 | 32,741 (16.1%) | hair, soft, thick, brush, use, long, hold, dry, easy, feel | 22,319 | 0.052 to 0.079 | 8 to 150 |
| 1 | 19,050 (9.4%) | love, daughter, color, absolutely, buy, soft, beautiful, order, gift, granddaughter | 8,209 | 0.108 to 0.132 | 8 to 9 |
| 2 | 15,354 (7.5%) | great, price, quality, value, buy, look, color, fit, smell, brush | 7,915 | 0.085 to 0.094 | 8 to 10 |
| 3 | 15,091 (7.4%) | good, quality, price, value, far, smell, pretty, buy, look, brush | 7,976 | 0.101 to 0.137 | 8 to 12 |
| 4 | 42,331 (20.8%) | not, buy, money, expect, head, worth, small, waste, stay, bad | 27,108 | 0.085 to 0.091 | 8 to 16 |
| 5 | 12,954 (6.4%) | work, use, easy, perfectly, fine, brush, perfect, daughter, expect, well | 7,588 | 0.089 to 0.099 | 8 to 12 |
| 6 | 19,584 (9.6%) | product, use, excellent, smell, recommend, shampoo, amazing, conditioner, year, bottle | 11,717 | 0.092 to 0.112 | 8 to 38 |
| 7 | 10,226 (5.0%) | nice, quality, color, soft, price, pretty, size, fit, headband, come | 6,263 | 0.093 to 0.123 | 8 to 33 |
| 8 | 15,108 (7.4%) | cute, super, perfect, headband, fit, daughter, head, comfortable, wear, small | 6,889 | 0.099 to 0.113 | 8 to 12 |
| 9 | 21,015 (10.3%) | like, look, wig, picture, color, beautiful, wear, feel, natural, nothing | 12,727 | 0.077 to 0.088 | 8 to 9 |

Topic names are in `reviews_topics.csv` and `docs/decisions/topic_model.md`. They are left out here on purpose.

## 4. Overlap between topics

The 10 topics have 100 top-word positions in total and 64 different words, so 36 positions repeat a word used by another topic. The pairs that share the most top words:

| Topics | Shared top words (count) | Words |
|---|---|---|
| 2 and 3 | 7 | brush, buy, look, price, quality, smell, value |
| 2 and 7 | 4 | color, fit, price, quality |
| 0 and 5 | 3 | brush, easy, use |
| 3 and 7 | 3 | pretty, price, quality |
| 1 and 2 | 2 | buy, color |
| 1 and 7 | 2 | color, soft |

Topics 2, 3 and 7 are the ones documented as overlapping in `docs/decisions/topic_model.md` (they share quality, price and value vocabulary).

## 5. Other evidence on the topic model (already computed)

- Coherence c_v at k = 10 on a 20,000-review sample: NMF 0.571 and LDA 0.592 in the original sweep (`data/processed/topic_coherence_sweep.csv`). In the re-run with five seeds, NMF 0.558 to 0.571 and LDA 0.575 to 0.631 (`docs/results/section_3_4_facts.md`, section 8.2). LDA was higher than NMF at k = 10 for every seed.
- Stability of the full-data NMF model: with other seeds and the default initialization 98.9% to 99.0% of reviews keep their topic; with random initialization 71.1% to 83.3%; with 80% subsamples 63.0% to 99.0% (section 8.1 of the same file).
- Top-word overlap between topics: section 4 above.

## 6. What will be reported once the ratings are in

Nothing yet. After the file comes back the following can be computed and written here: the number of topics rated 1, 2 and 3 and the mean rating; for each topic whether `my_topic_name` matches the current name (judged by the author); and the comments. Limits to state with those results: one rater, who also chose the original names; ratings of 10 topics only; no second rater and therefore no agreement statistic. A second person rating the same file would add an agreement statistic.

## 7. Source

- Notebook: section "STEP 6, supervisor feedback", cell "topic interpretability".
- Original topic model and names: `docs/decisions/topic_model.md`, `docs/results/step2_topics.md`.
