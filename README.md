<div align="center">

# Integrating Unstructured Customer Reviews into Business Intelligence Dashboards Using NLP

**From 204,013 Amazon hair-care reviews to a Power BI dashboard that shows what customers write, not only how many stars they give.**

![Status](https://img.shields.io/badge/Status-Submitted%20Dec%202026-2a78d6?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![NLP](https://img.shields.io/badge/NLP-Sentiment%20%7C%20Topics-1baf7a?style=for-the-badge)
![Bachelor Thesis](https://img.shields.io/badge/Bachelor-Thesis-4a3aa7?style=for-the-badge)

</div>

| | |
|---|---|
| **Author** | Chinelo Lydia Nweke |
| **University** | Furtwangen University (HFU), Faculty of Business Information Systems |
| **Degree program** | International Business Information Systems (B.Sc.) |
| **First supervisor** | Prof. Dr. Simon Albrecht |
| **Second supervisor** | Prof. Dr. Leonard Noriega |
| **Semester** | Winter semester 2026/2027 |

---

## The Problem

Business intelligence dashboards usually reduce customer reviews to a star rating and a review count. The review text, the themes customers write about, and reviews that look suspicious stay invisible to the people who read the dashboard. This thesis builds and evaluates a prototype that turns the text into structured data (sentiment, topics, a suspicious-review flag) and places it next to the rating KPIs in a Power BI dashboard.

---

## Research Questions

Quoted from Section 1.3 of the thesis:

- **RQ1:** Which NLP techniques are suitable for extracting sentiment and thematic patterns from short customer reviews?
- **RQ2:** How can the extracted NLP results be modeled and visualized within a BI dashboard to support marketing and product-related decision-making?
- **RQ3:** To what extent does the integration of textual customer sentiment improve the interpretability of traditional rating-based business KPIs?
- **RQ4:** To what extent can unsupervised anomaly detection identify suspicious reviews, meaning statistical anomalies that may indicate fake reviews, and how does excluding them change sentiment-based KPIs?

---

## How It Works

```
 Amazon Reviews 2023 (All_Beauty)
 hair-care keyword filter, exact duplicates removed
                 |
                 v
 +-----------------------------------+
 | spaCy preprocessing               |   lemmas, stopwords removed,
 | (negation words kept)             |   HTML and video tags stripped
 +-----------------------------------+
                 |
                 v
 +-----------------------------------+
 | Sentiment: Twitter-RoBERTa        |   positive / neutral / negative
 +-----------------------------------+
                 |
                 v
 +-----------------------------------+
 | Topics: NMF on TF-IDF (k = 10)    |   10 named topics
 +-----------------------------------+
                 |
                 v
 +-----------------------------------+
 | Suspicious reviews:               |   flags at 1%, 3% and 5%
 | Isolation Forest (9 features)     |   contamination
 +-----------------------------------+
                 |
                 v
 +-----------------------------------+
 | Star schema export                |   fact_reviews + date, product,
 |                                   |   sentiment, topic dimensions
 +-----------------------------------+   + threshold table
                 |
                 v
 +-----------------------------------+
 | PostgreSQL database               |
 +-----------------------------------+
                 |
                 v
 +-----------------------------------+
 | Power BI dashboard (5 pages)      |   KPIs as DAX measures
 +-----------------------------------+
```

The whole pipeline lives in one notebook, [`Customer_Review.ipynb`](Customer_Review.ipynb), organized in 12 numbered parts from data loading to the PostgreSQL load, with a markdown explanation before each code cell and a findings cell after each result.

---

## Tech Stack

| Layer | Tools |
|---|---|
| Language | Python 3.12 |
| Data handling | pandas, NumPy |
| Preprocessing | spaCy (`en_core_web_sm`), langdetect |
| Sentiment | Hugging Face transformers, PyTorch (`cardiffnlp/twitter-roberta-base-sentiment-latest`; `nlptown/bert-base-multilingual-uncased-sentiment` as a comparison) |
| Topic modeling | scikit-learn (NMF, LDA), gensim (c_v coherence) |
| Anomaly detection | scikit-learn (Isolation Forest) |
| Visualization (notebook) | matplotlib, seaborn |
| Database | PostgreSQL, psycopg2 |
| Dashboard | Power BI Desktop and Power BI Service, DAX measures |
| Environment | Jupyter Notebook, nbconvert |

Exact package versions are pinned in [`requirements.txt`](requirements.txt).

---

## Dataset

| | |
|---|---|
| **Source** | Amazon Reviews 2023, McAuley Lab, UC San Diego (Hou et al., 2024) |
| **Category** | All_Beauty: 701,528 reviews, 112,590 product listings |
| **Filter** | Keyword matching on product titles, with exclusion filters for pet grooming and body or facial hair removal products |
| **Final dataset** | 204,013 hair-care reviews (206,225 candidate reviews, minus 2,212 exact duplicate records) |
| **Time span** | 16 July 2004 to 9 September 2023 |

| Subcategory | Reviews | Share |
|---|---:|---:|
| Accessories | 54,143 | 26.5% |
| Wigs and extensions | 53,976 | 26.5% |
| Formulation | 40,894 | 20.0% |
| Generic hair mention | 31,591 | 15.5% |
| Tools | 23,409 | 11.5% |

**The data is not included in this repository** (all `*.csv` files are git-ignored because of their size). To reproduce the results, download the All_Beauty review file and the All_Beauty metadata file from the Amazon Reviews 2023 project page (<https://amazon-reviews-2023.github.io/>) and convert them to CSV as described in [How to Run](#how-to-run).

> Hou, Y., Li, J., He, Z., Yan, A., Chen, X., & McAuley, J. (2024). Bridging language and items for retrieval and recommendation. *arXiv preprint* arXiv:2403.03952.

---

## Key Results

| RQ | Result |
|---|---|
| **RQ1: sentiment** | On 200 hand-labeled reviews (40 per star rating), Twitter-RoBERTa reached **65.5%** accuracy, the nlptown model **83.0%** and the star rating mapped to three classes **76.0%**. RoBERTa finds only **48.8%** of the truly negative reviews, so the negative shares in the dashboard are a lower bound. RoBERTa was kept for the dashboard because it was trained on human-labeled sentiment, not on ratings, so it is a signal independent of the star rating. |
| **RQ1: topics** | NMF (k = 10) was chosen over LDA for stability: **98.9% to 99.0%** of reviews kept their topic across seeds under default initialization. LDA had the higher c_v coherence (**0.592** against **0.571** at k = 10). The largest topic, **Complaints & Regret**, holds **20.8%** of the modeled reviews and has the highest negative share of any topic (**32.0%**). |
| **RQ2: dashboard** | The NLP results were modeled as a star schema (review fact; date, product, sentiment and topic dimensions; a separate threshold table) in PostgreSQL, with KPIs as DAX measures on **5** dashboard pages. All **six** managerial scenario questions were answered correctly **within three clicks** (median of one click). |
| **RQ3: rating vs text** | Rating and text sentiment mostly agree: **1.01%** of four- and five-star reviews have negative text, and **4.68%** of one- and two-star reviews have positive text. The positive text share fell from **65.4%** (2019) to **51.7%** (2022), in step with the mean rating (**4.042** to **3.657**), and the topic view shows the themes behind the trend. |
| **RQ4: suspicious reviews** | The Isolation Forest flagged **2,041 / 6,121 / 10,201** reviews at 1% / 3% / 5% contamination. In a manual check by one rater, **21** of the 100 most anomalous reviews were judged suspicious against **10** of 100 random reviews (p = 0.0507, borderline). Excluding the reviews flagged at 1% changes the mean rating from **3.892** to **3.894**. |

**Limitations:** one category on one platform; a small ground truth (200 reviews) labeled by a single rater, who also did all other manual steps; no labeled fake reviews, so flagged reviews are statistical anomalies, not confirmed fraud; and the dashboard test covered six questions without real users, so it shows technical functionality, not better decisions.

---

## Dashboard

The dashboard file [`dashboard/customer_review_dashboard_postgres.pbix`](dashboard/customer_review_dashboard_postgres.pbix) opens in Power BI Desktop and contains the imported data, so the pages and filters work without the database (a data refresh needs the PostgreSQL database). An online version is available in the Power BI Service for Furtwangen University accounts: <https://app.powerbi.com/links/fUb2jbirYV>.

### Page 1: Overview (RQ2)

Seven KPI cards (reviews, mean rating, net sentiment, positive, neutral and negative share, verified share), slicers for year and subcategory, and reviews, mean rating and positive share per year.

![Overview page](dashboard/Fig4.2_Overview.png)

### Page 2: Sentiment and Topics (RQ1, RQ2)

Share of reviews by topic, the sentiment mix of each topic, and the sentiment mix by subcategory.

![Sentiment and Topics page](dashboard/Fig4.3_Sentiment_and_Topics.png)

### Page 3: Rating vs Text (RQ3)

A matrix of star rating by text sentiment, two mismatch cards, a table and a scatter chart by subcategory, and mean rating and net sentiment by year.

![Rating vs Text page](dashboard/Fig4.4_Rating_vs_Text.png)

### Page 4: Suspicious Reviews (RQ4)

A threshold selector (1%, 3%, 5%), counts of flagged reviews, a KPI table with and without flagged reviews, the flagged share by year and subcategory, and a product table. The screenshot shows the 5% threshold.

![Suspicious Reviews page](dashboard/Fig4.5_Suspicious_Reviews_5pct.png)

### Page 5: Method and Limits (all RQs)

Model accuracy on the 200 hand-labeled reviews and the main limits of the analysis, so that readers can judge how far to trust the numbers on the other pages.

![Method and Limits page](dashboard/Fig4.6_Method_and_Limits.png)

---

## How to Run

**1. Install the environment** (Python 3.12):

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

**2. Add the raw data.** Download `All_Beauty.jsonl` and `meta_All_Beauty.jsonl` (see [Dataset](#dataset)), place them as `data/All_Beauty.jsonl/All_Beauty.jsonl` and `data/meta_All_Beauty.jsonl/meta_All_Beauty.jsonl`, and convert them:

```bash
python src/jsonl_to_csv.py
```

This writes `data/All_Beauty.csv` and `data/meta_All_Beauty.csv`, the two files the notebook reads.

**3. Run the notebook.**

```bash
jupyter nbconvert --to notebook --execute --inplace Customer_Review.ipynb
```

- **Cache guard:** if `data/processed/hair_care_reviews_clean.csv` already exists, the notebook skips reloading the raw reviews and rerunning spaCy. On a fresh clone the file does not exist, so the first run builds it.
- **Full sentiment run:** scoring all reviews with RoBERTa is switched off by default (`RUN_FULL_SENTIMENT_ANALYSIS = False`), and the notebook loads the saved scores from `data/processed/sentiment_cardiffnlp_full.csv`. On a fresh clone, set the flag to `True` once to create that file. This run takes several hours on a CPU.
- **Robustness checks** (Part 10) are also behind a flag (`RUN_ROBUSTNESS_CHECKS`).
- **Runtime:** with the cached files in place, a full run takes about 20 to 30 minutes, most of it the language detection pass.
- **Reproducibility:** a fixed random seed of 42 is used everywhere (samples, model fits, robustness checks).

**4. Load the database and open the dashboard.** The last notebook part loads the star schema (`data/star_schema/*.csv`) into a PostgreSQL database named `customer_reviews`. Create a `.env` file in the project root with the connection settings `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER` and `PGPASSWORD` (the file is git-ignored and never committed). [`sql/start_database.bat`](sql/start_database.bat) starts the author's local PostgreSQL instance on Windows; adjust its paths for your own installation. Then open the `.pbix` file and refresh. [`sql/example_queries.sql`](sql/example_queries.sql) contains example queries that reproduce numbers from Chapter 4 of the thesis.

---

## Repository Structure

```
.
├── Customer_Review.ipynb     # the complete pipeline (Parts 1 to 12)
├── requirements.txt          # pinned Python packages
├── dashboard/                # Power BI file (.pbix), theme, and page screenshots
├── data/                     # raw and processed data (not in the repo, created locally)
│   ├── processed/            # intermediate CSV files written by the notebook
│   └── sample/               # placeholder
├── docs/
│   ├── decisions/            # method choices and the reasoning behind them
│   ├── literature/           # reference list (BibTeX) and literature map
│   ├── planning/             # schedule, supervisor feedback checklist, Power BI build guide
│   └── results/              # exact numbers from the executed notebook, one file per step
├── figures/                  # charts exported by the notebook (PNG)
├── notebooks/                # early weekly notes (week 1 and week 2)
├── sql/                      # database start script and example queries
└── src/                      # JSONL to CSV converter; other modules are unused stubs
```

---

## Use of AI Tools

Claude Code (Anthropic) was used as a coding aid during the implementation of the pipeline: to discuss implementation options and to write and debug code under the author's direction. The author decided on the methods, parameters and evaluation procedures, ran the notebook, and checked the outputs. All AI tools used for the thesis are declared in Appendix B of the thesis.

---

## Citation

```bibtex
@thesis{nweke2026reviews,
  author = {Nweke, Chinelo Lydia},
  title  = {Integrating Unstructured Customer Reviews into Business Intelligence Dashboards Using NLP},
  type   = {Bachelor's thesis},
  school = {Furtwangen University of Applied Sciences, Faculty of Business Information Systems},
  year   = {2026},
  month  = {12}
}
```

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
