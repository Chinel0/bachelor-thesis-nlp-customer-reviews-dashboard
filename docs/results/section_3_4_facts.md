# Section 3.4 Fact Sheet (Reliability and Validity)

Fact sheet only. No thesis prose. Every number has its source. Anything I could not verify from the repo says NOT FOUND.

Verified on 2026-11-09. Notebook is `Customer_Review.ipynb` (called "notebook" below, with 0-indexed cell numbers). Repo root is the project folder. There is only one notebook. The `notebooks/` folder holds `week1.md` and `week2.md` only.

Tags: **[recomputed]** means I recomputed it from the data files today. **[cell N]** means copied from an executed notebook cell. **[doc]** means copied from a repo doc, not recomputed.

---

## 1. RELIABILITY

### 1.1 Random seeds

Steps that are actually random, and their seed:

| Step | Seed | Source |
|---|---|---|
| Ground-truth sample draw (40 per star, then shuffle) | 42 | notebook cell 62 (`SEED = 42`, `random_state=SEED` for both the per-star draw and the shuffle) |
| NMF topic model, final fit (k=10, `max_iter=300`) | 42 | notebook cell 78 (`TOPIC_SEED = 42`) |
| k-selection sample (20,000 reviews) | 42 | `docs/decisions/topic_model.md` [doc]. The sweep code is NOT in the repo, see 5.1 |
| LDA in the coherence sweep | NOT FOUND | no LDA code or seed in the repo |
| `langdetect` full-dataset pass | 42 (`DetectorFactory.seed = 42`) | notebook cell 87 |
| Isolation Forest (200 estimators), sensitivity runs and final fit | 42 | notebook cells 107 and 109 (`IFOREST_SEED = 42`) |
| Suspicious-review manual-check sample (100 flagged, 100 random control, shuffle) | 42 | notebook cell 111 (`CHECK_SEED = 42`) |
| BERTopic | none | not run to completion, see 5.1 |

Steps that do NOT need a seed:
- RoBERTa and nlptown inference. They are forward passes with no sampling. [cell 53, cell 68]
- spaCy tokenization, stopword removal and lemmatization (cell 29 onward). Rules and a fixed trained tagger, no random component.
- TF-IDF vectorization and the star-to-sentiment mapping.
- Dynamic INT8 quantization (full run only). No seed is set. On the 300-review benchmark subset, quantized labels matched unquantized labels, with small confidence shifts (e.g. 0.985 to 0.980). [cell 52 text] Bit-for-bit repeatability of the quantized run was not tested: NOT FOUND.

Seeds that are NOT 42 (exploratory printing only, they feed no reported result):
- `random_state=7`: cell 40 (8 random reviews to inspect).
- `random_state=1`: cells 59 and 64 (example mismatches printed for reading).
- `random_state=42`: cells 15 and 50 (title previews, 20-review sample test).

### 1.2 Is preprocessing deterministic?

Yes. spaCy tokenization and lemmatization use rules and a fixed trained model, with no sampling, so the same text gives the same tokens. Caveat: the 2026-11-09 re-run did not re-execute it, because the cache guard loads `data/processed/hair_care_reviews_clean.csv` instead. So determinism is by design, not re-tested today.

### 1.3 Checkpointing in the full sentiment run

- The run writes results to disk every 2,000 reviews (`CHUNK_SIZE = 2000`, `BATCH_SIZE = 4`). On restart it reads `row_id` from the output file and skips rows already done. [cell 53]
- The run is guarded by `RUN_FULL_SENTIMENT_ANALYSIS = False`, so a normal "Run All" never re-triggers it. It was run once as a standalone script. [cell 53]
- Model: `cardiffnlp/twitter-roberta-base-sentiment-latest`, dynamic INT8 quantization (`torch.quantization.quantize_dynamic`). [cell 53]
- Actual runtime: **477.6 minutes (~8 hours)**, including one ~3.5-hour mid-run stall (machine sleep or throttle). [cell 54 text; cell 53 output]
- Benchmark estimate before the run: ~2.9 hours (19.70 reviews/sec, INT8, batch=4, on a 300-review subset). [cell 52 text]
- Output: 203,934 rows, 203,934 unique `row_id`s. [cell 55 output]
- Run date: 2026-10-08. [cell 53 output, "Oct 8 background run"]

### 1.4 Can the notebook be run top to bottom?

Yes. I ran `jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 Customer_Review.ipynb` on 2026-11-09.
- Exit code 0. 120 cells. **0 cells with an error output** [recomputed from the saved notebook].
- Wall clock: started 12:57:38, file written 13:29:27, so about 32 minutes.
- Only warning: nbformat `MissingIDFieldWarning` (cells have no `id` field). It is not an error.
- The last cell (Step 4, star schema export) reproduced the Step 3 KPIs from the exported tables: mean rating 3.892 (all) and 3.894 (excluding flagged), 61.00% and 60.97% positive.
- What a top-to-bottom run does not redo: the raw 701,528-row reload and spaCy pass (cache guard), the full RoBERTa run (flag is False, it loads the saved CSV), and regeneration of the labeling files (they refuse to overwrite).

### 1.5 Library versions (installed on this machine, 2026-11-09, via `pip list`)

| Package | Version |
|---|---|
| Python | 3.12.2 |
| spaCy | 3.8.16 |
| en_core_web_sm | 3.8.0 |
| transformers | 5.19.0 |
| torch | 2.14.1 |
| gensim | 4.4.0 |
| scikit-learn | 1.8.0 |
| bertopic | 0.17.4 |
| langdetect | 1.0.9 |
| pandas | 2.3.3 |
| numpy | 2.4.6 |

- `requirements.txt` pins only spaCy (3.8.16), transformers (5.19.0) and torch (2.14.1). Everything else is unpinned.
- spaCy 3.8.16 and en_core_web_sm 3.8.0 also appear in the submitted 3.3 text. [doc: `docs/thesis/3.3-methods-of-data-processing.md`]
- These are the versions installed today, not a log taken at the time of each past run. A per-run version log: NOT FOUND.
- TensorFlow was upgraded 2.17.0 to 2.21.0 to get BERTopic's dependency chain working with NumPy 2.x. [doc: `docs/decisions/topic_model.md`]

Model names:
- Main sentiment model: `cardiffnlp/twitter-roberta-base-sentiment-latest` [cell 53].
- Comparison model: `nlptown/bert-base-multilingual-uncased-sentiment` [cell 68].
- Model revision or commit hashes: NOT FOUND (no revision pinned in the code).

---

## 2. MEASUREMENT VALIDITY (200-review ground-truth sample)

### 2.1 How the sample was drawn

- Size 200. **40 per star rating, 1 to 5** [recomputed from `ground_truth_sample_reference.csv`: 40/40/40/40/40].
- Drawn from reviews with non-null text (203,934 reviews), not from all 204,013. [cell 62]
- Seed 42 for the per-star draw and for the final shuffle. [cell 62]
- The file given for labeling has exactly three columns: `review_id`, `text`, `label`. [recomputed from `data/processed/ground_truth_sample.csv`] It has no rating and no model prediction.
- Ratings are in a separate file, `ground_truth_sample_reference.csv` (`review_id`, `rating`).
- Rows were shuffled so the rating group cannot be read from row order. [cell 62]
- All 200 are labeled. [cell 62 output: "200 rows, 200 labeled"]
- What the repo can and cannot confirm: it confirms the file layout above. Whether you looked at ratings or predictions while labeling is your own statement to make. `docs/results/step1_sentiment.md` records it as "blind". The repo cannot prove it.

### 2.2 Distribution of your labels

| Label | Count |
|---|---|
| negative | 86 |
| neutral | 48 |
| positive | 66 |
| Total | 200 |

[recomputed from `ground_truth_sample.csv`; matches `docs/results/step1_sentiment.md`]

### 2.3 Three signals against your labels (n = 200, unweighted)

Star rating mapped 1-2 to negative, 3 to neutral, 4-5 to positive. [cell 67]

| Signal | Accuracy | Macro F1 |
|---|---|---|
| RoBERTa (cardiffnlp) | 0.655 | 0.643 |
| nlptown | 0.830 | 0.802 |
| Star rating (mapped) | 0.760 | 0.722 |

Per-class precision / recall / F1 (support: negative 86, neutral 48, positive 66):

| Signal | Class | Precision | Recall | F1 |
|---|---|---|---|---|
| RoBERTa | negative | 0.955 | 0.488 | 0.646 |
| RoBERTa | neutral | 0.403 | 0.604 | 0.483 |
| RoBERTa | positive | 0.714 | 0.909 | 0.800 |
| nlptown | negative | 0.926 | 0.872 | 0.898 |
| nlptown | neutral | 0.737 | 0.583 | 0.651 |
| nlptown | positive | 0.778 | 0.955 | 0.857 |
| Star rating | negative | 0.863 | 0.802 | 0.831 |
| Star rating | neutral | 0.550 | 0.458 | 0.500 |
| Star rating | positive | 0.762 | 0.924 | 0.836 |

Source: notebook cells 67 to 69 (RoBERTa and nlptown), reproduced today by `scratchpad/gt_eval.py`. The values match the cell outputs exactly.

nlptown status: it had already been run on these 200 reviews, and only these 200, in cell 68, but the predictions were not saved. I re-ran it today on the same 200 with the same settings (`truncation=True`, `max_length=512`, `batch_size=8`) and saved the predictions to `data/processed/ground_truth_nlptown_predictions.csv` (gitignored). The result reproduces 0.830 and 0.802 exactly.

### 2.4 Confusion matrices (rows = your label, columns = prediction; order negative, neutral, positive)

| Signal | Matrix | PNG |
|---|---|---|
| RoBERTa | [[42, 37, 7], [2, 29, 17], [0, 6, 60]] | `figures/confusion_roberta.png` |
| nlptown | [[75, 9, 2], [4, 28, 16], [2, 1, 63]] | `figures/confusion_nlptown.png` |
| Star rating | [[69, 14, 3], [10, 22, 16], [1, 4, 61]] | `figures/confusion_star_rating.png` |

The PNGs are new (made today). Figures show counts, with the project's blue (`#2a78d6`).

### 2.5 Re-weighted accuracy (real star distribution)

The sample has 40 per star. The real data does not. Each sample review carries weight (real share of its star) / 40.

Weights from all 204,013 reviews [recomputed from `hair_care_reviews_clean.csv`]:

| Stars | Reviews in dataset | Weight (share) | Reviews in sample |
|---|---|---|---|
| 1 | 31,546 | 0.154627 | 40 |
| 2 | 13,685 | 0.067079 | 40 |
| 3 | 17,576 | 0.086151 | 40 |
| 4 | 23,596 | 0.115659 | 40 |
| 5 | 117,610 | 0.576483 | 40 |

| Signal | Accuracy (unweighted) | Accuracy (re-weighted) | Macro F1 (re-weighted, extra) |
|---|---|---|---|
| RoBERTa | 0.655 | **0.7906** | 0.6941 |
| nlptown | 0.830 | **0.8999** | 0.8374 |
| Star rating (mapped) | 0.760 | **0.8604** | 0.7415 |

- Check with the 203,934 non-null-text population (the pool the sample was actually drawn from): 0.7905, 0.8999, 0.8604. The difference is under 0.0001.
- Accuracy per star in the sample, used for the weighting:

| Stars | RoBERTa | nlptown | Star rating |
|---|---|---|---|
| 1 | 0.575 | 0.975 | 0.950 |
| 2 | 0.425 | 0.725 | 0.775 |
| 3 | 0.550 | 0.700 | 0.550 |
| 4 | 0.800 | 0.800 | 0.575 |
| 5 | 0.925 | 0.950 | 0.950 |

- Each per-star figure is based on 40 reviews. The weighted figures rest on 40 reviews carrying 57.6% of the weight in the 5-star group.

### 2.6 Second labeler and Cohen's kappa

No second labeler. No second label file exists in the repo, so Cohen's kappa is not available. This matches the existing 3.4 draft.

---

## 3. INTERNAL VALIDITY (defects found and fixed)

| # | Defect | How it was found | Reviews affected | Fix and where |
|---|---|---|---|---|
| 1 | HTML markup in raw text (`<br />` etc.) glued to neighbouring words, e.g. token `getting.<br` | Running the Week 2 pipeline on the full dataset and reading real outputs [cell 35] | **12,793 reviews, 6.27% of 204,013** [recomputed with regex `<[^>]+>`; all 12,793 contain `<br`] | Stripped from raw text before tokenization. Code: cell 36. Explanation: cell 35. Commit `22aba90` (2026-09-15) |
| 2 | Amazon video placeholders `[[VIDEOID:<id>]]` became one long garbage token | Same full-dataset inspection [cell 35] | **2,839 reviews, 1.39% of 204,013** [recomputed] | Stripped before tokenization. Cell 36. Commit `22aba90`. Follow-up: one video ID (`mo1AIMKIF774AF`) was not pure hex, so the first regex missed it and left 1 `videoid` token in the whole dataset. Regex widened from `[a-f0-9]+` to `[a-z0-9]+` [cell 35, cell 36] |
| 3 | 512-token truncation did not work: `truncation=True` alone did nothing for this tokenizer (`model_max_length` not set), so a long review crashed the pipeline with `RuntimeError: index 514 is out of bounds` | Oct 7 sample test, on a deliberately long review [cell 51] | Reviews over 512 subword tokens: **236 of 203,934, 0.116% (reported as 0.12%)**, max 2,132 tokens [recomputed today with the cardiffnlp tokenizer, special tokens included; 237 reviews are at or above 512] | Pass `max_length=512` together with `truncation=True`. Cells 50 and 53, commit `43683c1` (2026-10-07). Keep-first-512 is used for all reviews. No head-and-tail strategy. The fix was in place before the full run on 2026-10-08 |
| 4 | Row-alignment error in the validation check: the first merge renumbered rows after dropping missing text, but the sentiment file numbers them before dropping, so every row was matched to the wrong prediction | Oct 9 spot check. It gave a near-flat cross-tab (every star ~13-16% negative / 24-27% neutral / 57-63% positive) [cell 56] | The check only, not the pipeline output. All 203,934 predictions would have been misaligned in the check. No reported result used the wrong join | `row_id` = index before dropping, plus `assert len(merged) == len(sentiment_results)`. Cell 57, commit `77c954b` (2026-10-09). Convention restated in cell 61 |

Accuracy note on item 3: the existing 3.4 draft says the truncation "silently failed". The notebook's own wording is that truncation silently did nothing and the run then crashed. So no review was scored with a wrong truncation. The failure was loud, and it was caught on a 22-review test before the full run.

Other things fixed or caught that you may want to mention:
- **NMF topic order shifted between the 20,000 sample fit and the full fit.** Topics 4, 5, 6 and 9 had moved. Caught by comparing top words against the name list, mapping corrected before any downstream number. [`docs/results/step2_topics.md` 2a, cell 78 area]
- **Contamination 0.03 replaced by 0.01** after the sensitivity table existed, and the model was refit before anything was written up. [`docs/results/step3_suspicious_reviews.md`, "Caught during this step"]
- **Stale-variable preview bug** in the Step 3 manual-check export cell: `"blind" in dir()` picked up an old variable from Step 1a, so the notebook briefly displayed old Step 1 data under the Step 3 header. The saved CSV was correct. Fixed with a dedicated `preview_df`. Cell 111, commit `a74addc`.
- **`langdetect` false positives:** raw non-English share 13,427 (6.58%), but spot checks showed only Spanish is real (2,797, 1.37%). [`docs/results/step2_topics.md` 2d]
- **Excel re-saving the labeling CSV** as semicolon-delimited cp1252. Fixed with a fallback loader. `ground_truth_sample.csv` does fail a plain UTF-8 read on this machine. [cells 62 and 67; confirmed today]
- **559 reviews (0.27%) with an empty token list** are excluded from the topic model. [`docs/results/step2_topics.md` 2a]
- **79 reviews (null text)** have no sentiment prediction. [cell 55; `step3_suspicious_reviews.md` 3a]

---

## 4. EXTERNAL VALIDITY AND SCOPE

### 4.1 Dataset

- Platform: Amazon. Source: Amazon Reviews 2023, McAuley Lab, UCSD. [doc: 3.2]
- Category: All_Beauty, 701,528 reviews and 112,590 product listings [doc: 3.2, from the M4 PDF; not recomputed]. Sub-filter: hair care.
- Hair-care products: **41,484** [recomputed: rows in `hair_care_filtered.csv`]. Of these, **41,474** have at least one review in the final data [recomputed in the Step 4 export].
- 206,225 candidate reviews and 2,212 exact duplicate records removed [doc: 3.2 only; not found in any notebook output, not recomputed]. 206,225 minus 2,212 equals 204,013.
- Final reviews: **204,013** [recomputed: rows in `hair_care_reviews.csv` and `hair_care_reviews_clean.csv`]. 203,934 have text.

### 4.2 Language

Non-English reviews were checked (full dataset, `langdetect`, seed 42, 20.1 minutes). [`docs/results/step2_topics.md` 2d; cell 87]

| Language | Count | Share |
|---|---|---|
| English | 189,822 | 93.05% |
| Spanish | 2,797 | 1.37% |
| Too short to detect | 764 | 0.37% |
| Raw non-English total (excluding too-short) | 13,427 | 6.58% |

- Spot checks found only Spanish to be a real finding. The other flagged languages (ro, af, so, ca, no, sl, cy) were false positives on short English text. [`docs/decisions/topic_model.md`]
- Non-English reviews were not filtered out. Both sentiment models and the topic model ran on all reviews.

### 4.3 Time window [recomputed from `timestamp` in `hair_care_reviews_clean.csv`]

- First review: **2004-07-16**. Last review: **2023-09-09**. So 2023 is a partial year.
- Reviews per year:

| Year | Reviews | Cumulative share |
|---|---|---|
| 2004 to 2012 | 874 | 0.43% |
| 2013 | 1,340 | 1.09% |
| 2014 | 2,674 | 2.40% |
| 2015 | 7,300 | 5.97% |
| 2016 | 14,566 | 13.11% |
| 2017 | 17,056 | 21.47% |
| 2018 | 20,128 | 31.34% |
| 2019 | 29,708 | 45.90% |
| 2020 | 42,950 | 66.95% |
| 2021 | 45,131 | 89.08% |
| 2022 | 18,514 | 98.15% |
| 2023 | 3,772 | 100.00% |

- Shortest run of whole years holding at least 95%: **2015 to 2022 (95.76%)**.
- Other windows: 2015 to 2023 holds 97.60%. 2014 to 2023 holds 98.91%. 2013 to 2023 holds 99.57%.
- Peak year 2021 with 45,131 reviews (matches 3.2). Before 2013: 0.43% of reviews (874).
- Star distribution of all 204,013 reviews: 1 star 15.46%, 2 stars 6.71%, 3 stars 8.62%, 4 stars 11.57%, 5 stars 57.65% (matches the 57.6% and 15.5% in 3.2).

---

## 5. TOPIC MODELING AND SUSPICIOUS REVIEW RELIABILITY

### 5.1 Topic modeling

Coherence (c_v), 20,000-review sample, k = 5 to 20. Source: `data/processed/topic_coherence_sweep.csv`.

| k | LDA | NMF | k | LDA | NMF |
|---|---|---|---|---|---|
| 5 | 0.6028 | 0.5482 | 13 | 0.5742 | 0.5643 |
| 6 | 0.6252 | 0.5507 | 14 | 0.5656 | 0.5654 |
| 7 | 0.5872 | 0.5631 | 15 | 0.5180 | 0.5615 |
| 8 | 0.5795 | 0.5706 | 16 | 0.5709 | 0.5665 |
| 9 | 0.5623 | 0.5760 | 17 | 0.5453 | 0.5614 |
| 10 | 0.5916 | 0.5709 | 18 | 0.5664 | 0.5594 |
| 11 | 0.5544 | 0.5734 | 19 | 0.5571 | 0.5616 |
| 12 | 0.5705 | 0.5662 | 20 | 0.5527 | 0.5659 |

- Chosen: **NMF, k = 10** (coherence 0.5709). NMF's highest coherence is at k = 9 (0.5760). k = 10 was chosen because the complaint topic separates out, not for the number. [`docs/decisions/topic_model.md`]
- **LDA coherence is higher than NMF at 10 of 16 values of k (5, 6, 7, 8, 10, 12, 13, 14, 16, 18), including k = 10 (0.5916 vs 0.5709).** NMF is higher at 9, 11, 15, 17, 19 and 20. LDA range 0.518 to 0.625. NMF range 0.548 to 0.576. NMF was chosen on curve smoothness and on reading top words, not on higher coherence. [recomputed from the CSV; reasons from the decision doc]
- Final fit: 203,454 of 204,013 documents (99.73%), 10,092 TF-IDF terms, seed 42, 17.7 seconds. [`docs/results/step2_topics.md` 2a; cell 78]
- Seeds: sweep sample seed 42 [doc], NMF seed 42 [cell 78]. LDA seed: NOT FOUND.
- **The sweep code is not in the repo** (`src/topic_modeling.py` is an empty stub; the notebook has no coherence code). Only the CSV and `figures/topic_coherence_sweep.png` exist. The `gensim` CoherenceModel settings: NOT FOUND.
- **Stability across seeds: tested on 2026-11-10, see section 8.** Before that date only seed 42 had been run.
- Stability across corpus size: topic order is not stable between the 20,000 sample fit and the full fit (topics 4, 5, 6, 9 shifted). [`docs/results/step2_topics.md` 2a]
- Topics 2, 3 and 7 overlap (quality, price, value language). [`docs/decisions/topic_model.md`]
- BERTopic: not run to completion. Not part of the results.

### 5.2 Suspicious review detection

Isolation Forest, seed 42, 200 estimators, 9 standardized features, full 204,013 reviews. [cells 107, 109]

| Contamination | Reviews flagged | Near-duplicate enrichment | Product-burst enrichment | User-burst enrichment | Unverified enrichment |
|---|---|---|---|---|---|
| 0.01 | 2,041 | 49.6x | 14.9x | 58.6x | 7.9x |
| 0.03 | 6,121 | 20.8x | 14.6x | 33.3x | 6.6x |
| 0.05 | 10,201 | 14.0x | 11.6x | 20.0x | 5.6x |

[`docs/results/step3_suspicious_reviews.md` 3b]

- Final value 0.01, flags 2,041 (1.00%). [same doc, 3c; `suspicious_review_flags.csv` recomputed today: 2,041 flagged, 201,972 not]
- Baselines used for the enrichment: 8.1% unverified, 0.057% near-duplicate (Jaccard 0.8 or higher), 0.518% in a 5+ product-day burst, 0.170% in a 3+ user-day burst. [same doc, 3b]
- Stability across seeds: tested on 2026-11-10, see section 8. The flagged set is only partly stable.
- The enrichment checks use signals that are also model inputs (near-duplicate, burst and verified-purchase features), so they are not fully independent of the model. Flagging this as a fact, not a conclusion.

---

## 6. RESULTS THAT BELONG IN CHAPTER 4, NOT 3.4

Keep these out of 3.4 (they are findings, not method):
- Rating vs text mismatch: 1,420 of 141,134 four- and five-star reviews predicted negative (1.01%); 2,115 of 45,227 one- and two-star reviews predicted positive (4.68%). [`step1_sentiment.md` 1c]
- Full-dataset sentiment split: 61.0% positive (124,458), 25.2% neutral (51,321), 13.8% negative (28,155). Sentiment by star, by sub-category (wigs 18.3% negative) and over time. [1e]
- The star-rating-by-sentiment cross-tab (1-star 57.6% negative, 5-star 87.4% positive). [cell 57]
- The accuracy and macro F1 comparison of RoBERTa, nlptown and star rating (section 2.3 to 2.5 here) is the RQ1 result. It belongs in 4.1. 3.4 can only mention the 200-review sample design (section 2.1, 2.2, 2.6). The existing 3.4 draft currently quotes 76.0%, 65.5%, 0.643 and 48.8%.
- Topic sizes and topic by sentiment table (Complaints & Regret 20.8% of reviews, 32.0% negative). [`step2_topics.md` 2b, 2c]
- KPI comparison, all reviews vs excluding flagged (mean rating 3.892 vs 3.894, helpful votes 0.940 vs 0.855). [`step3_suspicious_reviews.md` 3d]
- Round-1 manual check (labeled yes / unsure / no, reported as suspicious / ambiguous / no_sign): 21 suspicious of 100 flagged vs 10 of 100 random control; chi2 = 3.818, p = 0.0507. [3e]
- Contamination enrichment table (5.2) and the feature counts in `step3_suspicious_reviews.md` 3a. These are method-adjacent. Keep the choice of 0.01 in 3.4 at most, and the numbers in Chapter 4.
- Language shares (4.2) and year counts (4.3) are scope facts. They fit 3.2 or 3.4 external validity, not Chapter 4.

---

## 7. CHECKS AGAINST THE CURRENT `docs/thesis/3.4-reliability-and-validity.md` DRAFT

I did not edit that file. These are the places where it differs from the repo:
- "Every stochastic step ... uses a fixed random seed (42)": true for the sample draw, NMF, Isolation Forest, `langdetect` and the manual-check sample. Exploratory example printing uses seeds 7 and 1 (section 1.1). The wording "train/inference batching" does not match anything in the repo: there is no training, and inference needs no seed.
- "approximately eight hours": correct (477.6 minutes), but it includes a ~3.5-hour stall. The benchmark estimate was ~2.9 hours.
- "6.3% and 1.4%": confirmed (6.27% and 1.39%).
- "truncation configuration that silently failed": the truncation did nothing and the run crashed with a RuntimeError. See the accuracy note under section 3.
- "concentrated in 2014-2023": 2014 to 2023 holds 98.91%. The shortest window holding 95% is 2015 to 2022.
- Numbers 76.0%, 65.5%, macro F1 0.643, 48.8% negative recall, 1.01% and 4.68%: all confirmed.
- Not in the draft but verified: re-weighted accuracy (2.5). The draft's 76.0% for star rating is the unweighted figure.
- `docs/decisions/sentiment_model.md` still says "Status: Decided ... Implementation not yet started" in its header. It is out of date, since the full run finished 2026-10-08.

---

## 8. SEED STABILITY AND LDA RE-RUN (added 2026-11-10)

Code: notebook Step 5 robustness cells (see `Customer_Review.ipynb`). Results files: `data/processed/robustness_*.csv`. All values below are copied from those files. These runs are new and are not the original sweep.

### 8.1 NMF, full dataset, k = 10 (203,454 reviews, 10,092 terms, same TF-IDF settings as the final fit)

Each refit is matched to the seed-42 fit by top-10 word overlap (Hungarian matching), then compared review by review.

| Variant | Runs | Same-topic agreement | Adjusted Rand index | Mean topic top-word Jaccard |
|---|---|---|---|---|
| Default init, seeds 1 to 4 | 4 | 98.9% to 99.0% | 0.975 to 0.976 | 0.982 |
| Random init, seeds 42, 1, 2, 3, 4 | 5 | 71.1% to 83.3% | 0.433 to 0.616 | 0.785 to 1.000 |
| 80% subsamples, 4 draws | 4 | 63.0% to 99.0% | 0.615 to 0.977 | 0.563 to 0.945 |

One subsample (seed 2) recovered the topics only partly (mean top-word Jaccard 0.563, minimum 0.111). Source: `robustness_nmf_stability.csv`.

### 8.2 LDA vs NMF at k = 10, 20,000-review sample (seed 42 sample), five seeds

| Model | Coherence c_v (min / mean / max) | Topics with a Spanish stopword (per run) | Generic sentiment words in top-10 lists (per run) |
|---|---|---|---|
| LDA (gensim, 5 passes, 50 iterations) | 0.575 / 0.600 / 0.631 | 0 in 4 runs, 1 in one run (seed 3) | 12 to 19 of 100 |
| NMF (default init and random init, 6 runs) | 0.558 / 0.563 / 0.571 | 0 in all runs | 14 of 100 in all runs |

- LDA was higher than NMF at k = 10 for every seed. LDA spread across seeds is 0.056, NMF spread is 0.014.
- Absolute values differ from the original sweep (NMF k = 10 was 0.571 there, 0.558 for the same default-init setting here) because the original code is not in the repo. Compare direction only.
- The only Spanish word found was "el" in one LDA topic (seed 3).
- Generic sentiment word list: great, good, love, nice, like, perfect, excellent, amazing, cute, beautiful, pretty, happy, best. Spanish stopword list: 18 common words, defined in the cell.
- Source: `robustness_lda_vs_nmf_k10.csv` and `robustness_k10_top_words_sample.csv`.

### 8.3 Isolation Forest, contamination 0.01, seeds 42, 1, 2, 3, 4

| Seed | Flagged | Overlap with saved flags (shared / either) | Share of saved flags re-flagged | Spearman, scores vs saved | Top-100 overlap with saved top 100 |
|---|---|---|---|---|---|
| 42 | 2,041 | 1.000 | 1.000 | 1.000 | 100 |
| 1 | 2,041 | 0.709 | 0.829 | 0.981 | 69 |
| 2 | 2,041 | 0.663 | 0.797 | 0.980 | 70 |
| 3 | 2,041 | 0.748 | 0.856 | 0.978 | 57 |
| 4 | 2,041 | 0.733 | 0.846 | 0.984 | 67 |

Seed 42 reproduces the saved `suspicious_review_flags.csv` exactly. Source: `robustness_iforest_stability.csv`.

### 8.4 Corrections to earlier statements

- The topic IDs in `docs/decisions/topic_model.md` are from the 20,000-sample fit. The full-dataset IDs differ for four topics: Complaints & Regret is 4 (not 9), Ease of Use is 5 (not 6), Shampoo/Conditioner is 6 (not 5), Wig Appearance is 9 (not 4). Source: notebook cell 80. The full-fit top words are in `robustness_nmf_full_top_words.csv` and in the output of cell 78.
- NMF full fit time: 17.7 s in the documented run, 21.4 s in the 2026-11-09 re-run.
- The earlier claim that LDA mixed in non-English and generic words more than NMF was not reproduced in section 8.2.
- Contamination enrichment values (section 5.2 table) were slightly off because they were computed with rounded baselines. Exact values, recomputed 2026-11-10 from `suspicious_review_features.csv`: 1%: 49.6x, 14.9x, 58.6x, 7.9x; 3%: 20.8x, 14.6x, 33.3x, 6.6x; 5%: 14.0x, 11.6x, 20.0x, 5.6x (near-duplicate, product burst, user burst, unverified). Flagged counts (2,041, 6,121, 10,201) are unchanged. `docs/results/step3_suspicious_reviews.md` is corrected.
- Round-1 manual check, recomputed 2026-11-10 from `fake review.csv` (the author's legacy file name; labels yes / unsure / no mapped to suspicious / ambiguous / no_sign): flagged group 67 no_sign, 12 ambiguous, 21 suspicious; random group 70, 20, 10. Chi-square with continuity correction p = 0.0507 (ambiguous counted as not suspicious), p = 0.0897 (ambiguous excluded). Without continuity correction p = 0.0316. Fisher exact p = 0.0494. Of the 100 random reviews, 5 were also model-flagged; 9 of the 95 unflagged random reviews were judged suspicious.
- Flagged vs other reviews (means, recomputed): verified 36.1% vs 92.5%; reviews by the same author 12.6 vs 1.2; review length 125.1 vs 30.9 words; helpful votes 9.29 vs 0.855. Unverified share among flagged 63.9%.
