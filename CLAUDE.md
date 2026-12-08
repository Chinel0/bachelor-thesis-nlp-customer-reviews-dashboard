# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Bachelor thesis (Chinelo Lydia Nweke, matriculation 277528, supervisors
Prof. Dr. Simon Albrecht and Prof. Dr. Leonard Noriega): *Integrating
Unstructured Customer Reviews into Business Intelligence Dashboards
Using NLP*. Dataset: Amazon Reviews 2023 (McAuley Lab, UCSD), All_Beauty
category filtered to hair-care products (~204,013 reviews). Pipeline:
preprocessing → sentiment analysis → topic modeling → suspicious review
detection → BI dashboard (Power BI).

Four research questions (authoritative wording is in the submitted PDF,
`Chinelo_Nweke_First_Thesis_M4.pdf`, Section 1.3 — don't infer from
casual commit messages, which have been imprecise about this before):
- **RQ1**: which NLP techniques suit extracting sentiment *and*
  thematic patterns from short reviews — covers both the sentiment
  model and the topic model.
- **RQ2**: how extracted NLP results are modeled/visualized in a BI
  dashboard — this is the Power BI dashboard work, not yet built.
- **RQ3**: does integrating text sentiment improve interpretability of
  traditional (rating-based) business KPIs.
- **RQ4**: can unsupervised anomaly detection identify suspicious reviews
  (the M4 wording says "potentially fake"; see Terminology),
  and how does excluding them affect sentiment-based KPIs.

## Commands

No build/lint/test suite — this is a single-notebook data science
pipeline, not a package. The practical equivalent of "run the tests"
is executing the whole pipeline and checking it completes clean:

```bash
jupyter nbconvert --to notebook --execute --inplace Customer_Review.ipynb
```

This takes ~20-30 minutes on a full run (dominated by the full-dataset
`langdetect` pass), well under the 2-hour threshold past which the
user should be warned before running. `pip install -r requirements.txt`
sets up the environment; no pinned versions for most packages except
spaCy/transformers/torch (version conflicts have bitten before — see
Gotchas below).

To edit notebook cells programmatically (the `NotebookEdit` tool's Read
precondition fails on this file — it's too large), read/write the
`.ipynb` JSON directly with Python (`json.load`/`json.dump`,
`indent=1` to match the existing file's formatting), then re-run
nbconvert to execute and verify. This has been the working pattern all
session.

## Architecture

**One notebook, not a package.** `Customer_Review.ipynb` at the repo
root is the entire pipeline — loading, filtering, EDA, preprocessing,
sentiment analysis, topic modeling, suspicious review detection. `src/*.py`
are unused TODO stubs from early planning; don't modularize the
pipeline into them unless explicitly asked — the project's established
convention is everything lives in the one notebook, documented inline
with markdown cells narrating each step chronologically (`# WEEK 1`,
`# WEEK 2 — PREPROCESSING`, `# WEEKS 6-7 — SENTIMENT ANALYSIS`,
`# STEP 2 — TOPIC MODELING`, `# STEP 3 — SUSPICIOUS REVIEW DETECTION`, etc.).
New pipeline work should be added as new cells appended to this
notebook, not as separate scripts.

**Cache-guard pattern.** The notebook's early cells check
`os.path.exists(CLEAN_CSV)` (`data/processed/hair_care_reviews_clean.csv`)
and skip reloading the 701,528-row raw `data/All_Beauty.csv` and
rerunning the full spaCy pipeline if the processed file already
exists. This is load-bearing: this machine has previously hit
MemoryError crashes from the raw reload + spaCy rerun on every
verification run, and the guard is what makes `nbconvert --execute`
practical to run repeatedly. Don't remove or bypass it. For the same
reason, `clean_tokens` is kept as a JSON string (not a parsed list)
until the Week 2 pipeline cell that genuinely needs it as a list —
`pd.DataFrame.duplicated()` can't hash list columns, and an earlier
EDA cell runs before clean_tokens exists in the notebook's narrative.

**Idempotent sample/export cells.** Cells that create a file for the
user to manually label (`ground_truth_sample.csv`,
`suspicious_review_manual_check.csv`) check `os.path.exists()` first and
refuse to regenerate if the file exists, to avoid silently overwriting
in-progress manual labels. Follow this pattern for any future
manual-labeling export.

**Robust CSV loading.** Files the user has opened/saved in Excel on
Windows sometimes come back semicolon-delimited and cp1252-encoded
instead of comma/UTF-8, depending on regional settings. Every cell
that reads a user-edited CSV wraps the read in
`try: pd.read_csv(path) except (UnicodeDecodeError, pd.errors.ParserError): pd.read_csv(path, sep=";", encoding="cp1252")`
(or `utf-8-sig` for files that came from LibreOffice). Apply this to
any new manual-editing round-trip.

**`data/processed/*.csv` are the pipeline's working state, not
committed.** `.gitignore` has a blanket `*.csv` rule — only code,
notebook, figures, and docs are tracked. Don't expect these files to
exist on a fresh clone; they're regenerated by running the notebook.

**Power BI reads from PostgreSQL, not the CSVs.** The last notebook
step (Step 7) loads `data/star_schema/*.csv` into the PostgreSQL
database `customer_reviews` on `localhost:5433` (a project-only
instance, data dir `C:\Users\nweke\pgdata_bi`; credentials only in the
git-ignored `.env`). The dashboard file is
`dashboard/customer_review_dashboard_postgres.pbix`. The instance is
not a Windows service — start it with `sql/start_database.bat` after a
reboot, or Step 7 and Power BI refresh fail. SQL Server Express (2022
and 2019) cannot run on this machine (engine crashes at startup); see
`docs/decisions/sql_database.md`. Don't touch the separate PostgreSQL
17 service on port 5432 — its password is unknown.

**`docs/` is organized by purpose, not chronology** — know which one
to write to:
- `docs/decisions/*.md` — model/method choice + reasoning (e.g. why
  NMF over LDA, why contamination=0.01). Written once a decision is
  made, updated if the decision changes.
- `docs/results/*.md` — exact numbers copied from executed,
  `nbconvert`-verified notebook cells. Never estimated or invented.
  One file per pipeline step (`step1_sentiment.md`, `step2_topics.md`,
  `step3_suspicious_reviews.md`).
- `docs/thesis/*.md` — drafted thesis prose, numbered to match actual
  thesis chapter/section numbers (`3.1-...md`, `4.1-...md`), for the
  user to copy into Word. 3.1-3.3 are verbatim from the actual
  submitted M4 PDF, not just chat drafts — check the PDF before
  assuming a `docs/thesis/` file is still accurate if the user has
  resubmitted since.
- `docs/planning/weekly-goals.md` — the schedule. Has a "REVISED
  SCHEDULE" section at the top (current) and the original Sept-Oct
  daily-task plan below (superseded, kept as historical record).

**GitHub Projects board is the authoritative task tracker**, not just
documentation: project 4, owner `@me`
(`gh project item-list 4 --owner "@me"`). Status field uses date-based
buckets (`Nov 2 (Topics)`, `Nov 9 (Fake Reviews)`, etc.) matching the
revised schedule, layered over older week-based buckets (`Week 10`,
`Weeks 8-9`) from the original plan — reconcile old and new items
against each other when a step completes (check whether old daily-task
cards are functionally satisfied by the new Step-based work before
assuming they still need doing).

## Conventions

- Fixed random seed 42 everywhere (sampling, model fits, train/test
  splits) — reproducibility is a stated thesis requirement.
- Figures saved as PNG to `figures/`. Fixed categorical palette (blue
  `#2a78d6`, orange `#eb6834`, aqua `#1baf7a`, yellow `#eda100`,
  magenta `#e87ba4`, green `#008300`, violet `#4a3aa7`, red `#e34948`).
  Sentiment/polarity specifically uses negative=red, neutral=gray
  (`#898781`), positive=blue — not red/green, for colorblind
  accessibility (`SENTIMENT_COLORS` dict, defined once in the
  notebook's Step 1e cell and reused in later sentiment-by-X charts).
- Results docs and thesis drafts report exact numbers only, copied
  from executed/verified notebook output — never estimate or round
  speculatively. If a number isn't computed yet, say so rather than
  approximating.
- When a mistake is caught after a notebook run (wrong parameter,
  stale variable, mislabeled mapping), the fix-and-rerun gets written
  up honestly in the relevant decision/results doc rather than quietly
  corrected — this project's own history of caught bugs is treated as
  part of the methodology write-up (see "Caught during this step"
  notes in `docs/decisions/` and `docs/results/`).

- **Terminology (supervisor feedback, Nov 2026).** Isolation Forest
  output is "suspicious" / "flagged", never "fake" or "fraudulent"
  (it finds statistical anomalies, not confirmed fraud). Model column:
  `is_suspicious`. The rater's labels are `rater_label` (suspicious /
  ambiguous / no_sign), kept apart from the model column. The author's
  round-1 file `data/processed/fake review.csv` (legacy name, `is_fake`
  column) is never modified. Report manual-check results as "share
  judged suspicious by one rater", not as precision of fake detection.
  In KPI comparisons say "changes", never "improves".

## Gotchas

- `gensim`'s `CoherenceModel` uses multiprocessing; on Windows this
  needs the calling script wrapped in `if __name__ == "__main__":` or
  it crashes on process bootstrapping.
- `bertopic`/`umap-learn`'s dependency chain unconditionally imports
  TensorFlow; a NumPy 2.x build conflicts with older TensorFlow —
  fixed previously by upgrading TensorFlow rather than downgrading
  NumPy (spaCy/torch/pandas depend on NumPy 2.x working).
- NMF's topic ordering is **not stable** across different corpus
  sizes even with a fixed seed — a topic-naming map built from a
  sample fit will not line up with topic IDs from a full-dataset fit.
  Always re-verify topic names against actual top words after
  changing the fitting corpus, don't assume index stability.
- This machine has a history of running low on RAM/disk — if a
  background `nbconvert` run fails to even launch (`uv_spawn` /
  generic spawn errors, or trivial shell commands failing), check free
  RAM before assuming the notebook/code is broken.
