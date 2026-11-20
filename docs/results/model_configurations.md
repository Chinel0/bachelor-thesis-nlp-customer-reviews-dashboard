# Model Configurations and Evaluation Procedures (for Chapter 3)

Answers the supervisor's request that Chapter 3 specify the selected NLP models, their configuration and the evaluation procedures. Facts only, taken from the notebook code and the result files. Each statement names its source. Anything that could not be found is listed in section 8.

## 1. Environment

| Item | Value |
|---|---|
| Python | 3.12.2 |
| spaCy / `en_core_web_sm` | 3.8.16 / 3.8.0 |
| transformers / torch | 5.19.0 / 2.14.1 |
| scikit-learn | 1.8.0 |
| gensim | 4.4.0 |
| scipy / numpy / pandas | 1.16.3 / 2.4.6 / 2.3.3 |
| langdetect | 1.0.9 |
| Hardware | CPU only, no GPU (`device=-1`) |

Versions are those installed on 2026-11-20, read with `importlib.metadata`. They are not a log from the time of each run (see section 8). `requirements.txt` pins only spaCy, transformers and torch. Fixed random seed 42 is used for every stochastic step that feeds a reported result (sampling, NMF, language detection, Isolation Forest, bootstrap).

## 2. Text preprocessing (used for topic modeling and for the Jaccard feature, not for sentiment)

Source: notebook cells 29 to 38 (Week 2 pipeline). Sentiment models receive the raw text instead.

1. **Raw text cleaning** (`clean_raw_text`): remove Amazon video placeholders with the regular expression `\[\[VIDEOID:[a-z0-9]+\]\]` (case-insensitive) and HTML tags with `<[^>]+>`, each replaced by a space. Affected: 12,793 reviews with HTML tags (6.27%) and 2,839 with placeholders (1.39%), recomputed on 2026-11-10.
2. **Parsing:** `spacy.load("en_core_web_sm", exclude=["parser", "ner"])`. Active components: tok2vec, tagger, attribute_ruler, lemmatizer. Documents are processed with `nlp.pipe(texts, batch_size=200)`.
3. **Tokens kept:** the lower-cased lemma of every token that is not whitespace and is not a spaCy stopword. Negation words are kept even though spaCy lists them as stopwords: `not`, `n't`, `no`, `never`, `nothing`, `none`, `neither`, `nor`, `without` (matched on the lower-cased token text).
4. **Noise removal** (`remove_noise`): drop tokens that consist only of punctuation characters (`string.punctuation`, including emoticons such as ":)") and strip punctuation from the edges of the remaining tokens. Alphanumeric content such as "5/5" is kept.
5. **Output:** the list of tokens per review, stored as a JSON string in `clean_tokens`. Reviews with an empty list: 559 (0.27%), excluded from topic modeling.
6. **Review length** (`review_length`): number of whitespace-separated words in the raw text (equal to `len(text.split())` in the 20,000 reviews checked).
7. **Duplicates:** exact duplicate records (same user, same timestamp, same content) were removed once, before preprocessing (`drop_duplicates`); repeated texts by different users were kept (Section 3.2 of the thesis, notebook cell 21).

## 3. Sentiment analysis (RQ1, RQ3)

### 3.1 Main model

| Setting | Value | Source |
|---|---|---|
| Model | `cardiffnlp/twitter-roberta-base-sentiment-latest` | cell 53 |
| Architecture | RobertaForSequenceClassification, 12 layers, hidden size 768, vocabulary 50,265, labels negative, neutral, positive | local model configuration |
| Training (model card) | RoBERTa-base trained on about 124 million tweets (2018 to 2021), fine-tuned for sentiment on the TweetEval benchmark | Hugging Face model card (checked 2026-11-10) |
| Input | raw review text, no cleaning and no replacement of user names or links | cell 53 |
| Pipeline | Hugging Face `pipeline("sentiment-analysis")`, `truncation=True`, `max_length=512` | cell 53 |
| Truncation | first 512 subword tokens; `truncation=True` alone had no effect for this tokenizer, so `max_length=512` is set explicitly (found on 2026-10-07). 236 of 203,934 reviews (0.116%) are longer than 512 tokens | cells 50 and 51; recomputed 2026-11-10 |
| Quantization | dynamic INT8 on all `torch.nn.Linear` layers: `torch.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)`. On the 300-review benchmark sample the quantized labels matched the unquantized ones, with small confidence shifts | cells 52 and 53 |
| Batch size | 4 (chosen in a benchmark: 19.70 reviews per second quantized at batch 4, against 2.71 unquantized at batch 16) | cell 52 |
| Checkpointing | results written to disk every 2,000 reviews; a restart skips `row_id`s already in the output file | cell 53 |
| Output | `predicted_label` (negative, neutral, positive) and `predicted_score` (probability of the predicted class) per review, saved in `sentiment_cardiffnlp_full.csv` | cell 55 |
| Run | 2026-10-08, standalone script, 477.6 minutes including a stall of about 3.5 hours; 203,934 reviews (79 reviews without text are not scored) | cells 53 to 55 |
| Score summary | mean 0.720, minimum 0.336, maximum 0.990 | cell 55 output |
| Why this model | an independent signal: trained on human-labeled tweets, not on star ratings; has a neutral class | `docs/decisions/sentiment_model.md` |

### 3.2 Comparison model

| Setting | Value | Source |
|---|---|---|
| Model | `nlptown/bert-base-multilingual-uncased-sentiment` | cell 68 |
| Architecture | BertForSequenceClassification, 12 layers, hidden size 768, vocabulary 105,879, labels 1 to 5 stars | local model configuration |
| Training (model card) | multilingual BERT fine-tuned on product reviews in six languages to predict 1 to 5 stars | Hugging Face model card (checked 2026-11-10) |
| Pipeline | `pipeline("sentiment-analysis", truncation=True, max_length=512)`, `batch_size=8`, not quantized | cell 68 |
| Scope | run only on the 200-review labeled sample, not on the full dataset. The notebook recomputes the predictions in memory; they were also saved to `data/processed/ground_truth_nlptown_predictions.csv` when the 200 reviews were re-scored on 2026-11-10 (same metrics) | `docs/decisions/sentiment_model.md`; cell 68 |
| Mapping to three classes | 1 or 2 stars negative, 3 stars neutral, 4 or 5 stars positive | cell 68 (`map_nlptown`) |

### 3.3 Star rating as a third signal

The star rating is mapped in the same way: 1 or 2 negative, 3 neutral, 4 or 5 positive (cell 67, `map_rating`).

### 3.4 Language detection (limitation check)

`langdetect` 1.0.9, `DetectorFactory.seed = 42`, applied to the raw text of all reviews; texts shorter than 3 characters are labeled `too_short`, detection errors `undetected` (cell 87). Run time 20.1 minutes. Results: `docs/results/step2_topics.md`, section 2d.

## 4. Topic modeling (RQ1)

| Setting | Value | Source |
|---|---|---|
| Input | the cleaned tokens of each review joined by spaces; 203,454 reviews with at least one token | cell 78 |
| Vectorizer | `TfidfVectorizer(max_df=0.5, min_df=5)`, otherwise scikit-learn defaults: unigrams (`ngram_range` (1, 1)), `norm` l2, `token_pattern` `(?u)\b\w\w+\b` (keeps tokens of two or more characters), no extra stop-word list | cell 78; `get_params` |
| Matrix | 203,454 documents by 10,092 terms | cell 78 output |
| Model | `NMF(n_components=10, random_state=42, max_iter=300)` | cell 78 |
| Other NMF settings (defaults) | solver `cd`, `beta_loss` `frobenius`, `tol` 0.0001, `alpha_W` 0.0, `l1_ratio` 0.0, `shuffle` False; `init=None`, which scikit-learn 1.8.0 resolves to `nndsvda` because 10 is not larger than min(documents, terms) (read from the library source) | `get_params`, `sklearn.decomposition._nmf` |
| Topic assignment | the topic with the highest weight in the review's row of W (`argmax`) | cell 80 |
| Fit time | 17.7 s (documented run), 21.4 s (2026-11-09 re-run), full dataset | `step2_topics.md`; cell 78 output |
| Choice of k | coherence c_v for k = 5 to 20 on a random sample of 20,000 reviews (seed 42), LDA against NMF; k = 10 chosen for interpretability (the complaint topic separates at k = 10, not at k = 9) | `docs/decisions/topic_model.md`; `data/processed/topic_coherence_sweep.csv` |
| Topic names | assigned manually by the author from the top 10 words | `docs/decisions/topic_model.md` |
| Re-run of the comparison (2026-11-10) | gensim `LdaModel(num_topics=10, passes=5, iterations=50)` on a dictionary filtered with `filter_extremes(no_below=5, no_above=0.5)`; NMF with the same vectorizer; c_v from `CoherenceModel(coherence="c_v", processes=1)` on the top 10 words; five seeds each | notebook section 5 (robustness) |

Known property: NMF topic order is not stable across corpus sizes (topics named on the 20,000-review sample moved in the full fit), so names are checked against the top words of every new fit.

## 5. Suspicious review detection (RQ4)

| Setting | Value | Source |
|---|---|---|
| Model | `IsolationForest(contamination=0.01, random_state=42, n_estimators=200)` | cells 107 to 109 |
| Other settings (defaults) | `max_samples` `auto` (the smaller of 256 and the number of reviews, per the scikit-learn documentation), `max_features` 1.0, `bootstrap` False | `get_params` |
| Inputs | nine features, each standardized with `StandardScaler` (mean 0, standard deviation 1); definitions in `docs/results/step3_features.md` | cell 105 |
| Output | `anomaly_score` = `decision_function` (lower is more anomalous); flagged = predicted outlier. The flagged share equals the contamination: 2,041 reviews (1%), 6,121 (3%), 10,201 (5%) | cell 109; `step3_thresholds.md` |
| Threshold | contamination 0.01 as the main level, 0.03 and 0.05 as sensitivity levels; rule and its limits in `docs/results/step3_thresholds.md` | |
| Stability | flagged sets under seeds 1 to 4 overlap the seed-42 set by 66% to 75% at 1% (Jaccard) | `step3_thresholds.md`, section 4 |

## 6. Evaluation procedures

### 6.1 Sentiment classification quality (RQ1)

- **Ground truth:** 200 reviews, 40 per star rating (1 to 5), drawn from the 203,934 reviews with text with `random_state=42` per star rating, then shuffled with `random_state=42` (cell 62). The labeling file held only `review_id`, `text` and an empty `label`; the star rating was kept in a separate file. One rater (the author) labeled positive, neutral or negative from the text alone. Counts: 86 negative, 48 neutral, 66 positive.
- **Compared signals:** RoBERTa, nlptown and the mapped star rating, each against the author's labels.
- **Metrics:** accuracy, macro F1 (unweighted mean over negative, neutral and positive), per-class precision, recall and F1, and the confusion matrix (rows are the labels) (cell 69). Results: `docs/thesis/4.1-sentiment-analysis-results.md`.
- **Re-weighting:** because the sample has the same number of reviews per star rating, accuracy is also weighted by the star rating's share of all 204,013 reviews. Weight of a sample review = (share of its star rating) divided by 40. Shares: 1 star 15.46%, 2 stars 6.71%, 3 stars 8.62%, 4 stars 11.57%, 5 stars 57.65%.
- **Uncertainty:** stratified bootstrap, 10,000 resamples (40 reviews drawn with replacement within each star rating), seed 42, 95% percentile intervals, also for the differences between signals (notebook cell "Step 1b addendum").
- **Agreement:** no second rater, so no agreement statistic.

### 6.2 Rating-text mismatch (RQ3)

- **Definition:** a review with 4 or 5 stars predicted negative, or with 1 or 2 stars predicted positive, by RoBERTa. On the 203,934 reviews: 1,420 of 141,134 (1.01%) and 2,115 of 45,227 (4.68%).
- **Check against labels:** among the 80 reviews with 1 or 2 stars in the labeled sample RoBERTa predicted positive for 10; the rater labeled 6 of them negative, 4 neutral and none positive. Among the 80 with 4 or 5 stars it predicted negative for 1, and the rater labeled 3 of the 80 negative. These counts are small.
- **Reading:** sentiment shares by star rating, sub-category and year (`docs/thesis/4.1-sentiment-analysis-results.md`).

### 6.3 Topic quality (RQ1)

- **Coherence:** c_v for k = 5 to 20, LDA against NMF, on 20,000 reviews; re-run at k = 10 with five seeds (section 4).
- **Stability:** refits with other seeds (default and random initialization) and with 80% subsamples. Each refit is matched to the seed-42 model by the Jaccard overlap of the top 10 words (Hungarian assignment), then compared review by review (same-topic agreement and adjusted Rand index). Results: `docs/results/section_3_4_facts.md`, section 8.1.
- **Interpretability:** the author rates each of the 10 topics from 1 to 3 from its top words and five representative reviews and gives each a name without seeing the current names (`docs/results/step2_topic_interpretability.md`). Ratings pending.
- **Overlap:** shared top words between topics (`step2_topic_interpretability.md`, section 4).

### 6.4 Suspicious review detection (RQ4)

- **Manual check:** 200 reviews, the 100 most anomalous at 1% and 100 random reviews from the rest, labeled blind to group by one rater (round 1: yes, unsure, no, reported as suspicious, ambiguous, no_sign). Comparison by Fisher's exact test, difference with a Newcombe-Wilson 95% interval, exact power (`docs/results/step3_manual_check.md`).
- **KPI comparison:** mean rating and sentiment shares for all reviews against reviews excluding the flagged ones at 1%, 3% and 5%, overall, per sub-category and per product with at least 50 reviews, with absolute and relative differences (`docs/results/step3_kpi_impact.md`). Differences are reported as changes, not as improvements.
- **Threshold sensitivity and stability:** `docs/results/step3_thresholds.md`.

### 6.5 Dashboard (RQ2)

- **Modeling:** star schema with one fact table and four dimensions plus a threshold table; relationships and measures in `docs/decisions/dashboard_design.md`. The fact table is checked against the notebook results (204,013 reviews, mean rating 3.892, 2,041 flagged reviews at 1%).
- **Business value:** scenario test with six managerial questions, answer key from the data, and per question whether it was answered, on which page and with how many clicks (`docs/results/dashboard_scenarios.md`). Not yet carried out.

## 7. Reproducibility

- The notebook `Customer_Review.ipynb` runs from top to bottom: the last complete run (2026-11-10, 124 cells) ended without an error. The cells added on 2026-11-20 (sections 6a to 6g, the updated star schema cell) have **not** been executed together in one top-to-bottom run, because drive C: was almost full (about 50 MB free) and a 30-minute run could fail halfway while writing result files. Each new cell was run separately against the same data and produced the numbers in the result files, every cell compiles, and a static check finds no undefined or leftover old names. Before submission, free disk space and run `jupyter nbconvert --to notebook --execute --inplace Customer_Review.ipynb` once. The run takes about 32 minutes or longer because of the language-detection pass; the cache guard skips the raw reload and the spaCy pass, and the full RoBERTa run is switched off.
- Expensive steps are guarded or cached: the full RoBERTa run (flag `RUN_FULL_SENTIMENT_ANALYSIS = False`, results in `sentiment_cardiffnlp_full.csv`), the preprocessing (`hair_care_reviews_clean.csv`), and the files the author labels (never overwritten).
- Result CSVs are not committed (`.gitignore` excludes `*.csv`); they are regenerated by running the notebook.

## 8. Not found or not recorded

- The code and the gensim settings of the original coherence sweep (k = 5 to 20): only the result file and the figure exist. The 2026-11-10 re-run has its own settings (section 4).
- Version logs from the time of each run: versions in section 1 are those installed on 2026-11-20.
- Hugging Face model revision hashes: no revision is pinned in the code.
- The run time of the spaCy preprocessing pass: the notebook loads the cached result, and no earlier output with the time was kept.
- BERTopic: considered, not run to completion, not part of the results.
