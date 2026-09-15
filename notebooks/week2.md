# Week 2 — Preprocessing Methodology Notes
*(Friday task: save cleaned dataset; write short methodology notes)*

## Pipeline overview
Four steps, each built and tested on its own day before being chained
into the full pipeline:

1. **Tokenization + lowercasing** (Monday) — spaCy's tokenizer component
   only, not the full NLP pipeline (tagger/parser/lemmatizer excluded),
   since tokenization alone doesn't need them and skipping them keeps it
   fast (~30s for all 204,013 reviews).
2. **Stopword removal + lemmatization** (Tuesday) — re-loads spaCy with
   `tagger` + `attribute_ruler` enabled (the rule-based lemmatizer needs
   POS tags to lemmatize correctly), `parser`/`ner` still excluded since
   neither is needed.
3. **Noise reduction** (Wednesday) — strips punctuation-only tokens and
   stray punctuation from token edges at the token level.
4. **Raw-text cleaning** (Thursday, added after full-dataset testing) —
   strips HTML tags and Amazon's `[[VIDEOID:...]]` media placeholders
   from the raw text *before* tokenization.

## Library choice: spaCy over NLTK
Chosen for three reasons: `nlp.pipe()` batching is Cython-fast at this
dataset's scale (204K+ reviews), NLTK's rule-based lemmatizer needs a
separate POS-tagging step to be accurate whereas spaCy's is integrated,
and one model object serves tokenization, lemmatization, and stopword
lookup consistently rather than stitching together separate NLTK tools.

## Design decisions worth flagging in the thesis

**Negation words are explicitly preserved despite being flagged as
stopwords.** spaCy's default English stopword list marks `not`, `n't`,
`no`, `never`, `nothing`, `none`, `neither`, `nor`, and `without` as
stopwords. For a sentiment analysis thesis this is a real methodological
risk, not a minor detail — removing them makes `"not good"` and `"good"`
collapse into identical tokens, destroying the exact signal the analysis
depends on. Verified directly against spaCy's vocabulary and against a
real review ("I will **not** be repurchasing" lost "not" before this fix
was added). A `NEGATION_WORDS` whitelist keeps these tokens regardless of
`is_stop`.

**This pipeline's output is intended for topic modeling, not necessarily
sentiment analysis.** Punctuation, case, and emphasis (`"!!!"`,
ALL-CAPS) are pure noise for LDA/bag-of-words topic modeling, which is
why they're stripped here — but they're real signal for lexicon-based
sentiment scoring (VADER specifically weights exclamation marks and
capitalization) and generally unhelpful to strip before feeding a
transformer model, which is trained on natural text. The raw `text`
column is left untouched throughout this entire pipeline for exactly
this reason — Week 6-7's sentiment analysis method choice should decide
independently whether to use the raw text or these cleaned tokens.

**Duplicate review handling stayed at the row level (Week 1), not the
text level.** Investigated whether to also drop rows with duplicate
*text* (as opposed to fully duplicate rows). Found 13,489 rows share
duplicate text with another row, but the content is dominated by short
generic phrases ("Love it", "Good", "Great") that different real
customers plausibly write independently — dropping these would remove
~6.6% of legitimate data for no real benefit. The one slice worth
scrutinizing (80 distinct duplicated texts of 15+ words, too long to
collide by chance) turned out to mostly be the same customer reviewing
several similar products with similar wording — still legitimate. No
additional dedup logic was added.

## Bugs found by testing on the full dataset, not just samples
Two raw-text artifacts only surfaced once the pipeline ran on all
204,013 reviews and outputs were actually inspected, rather than trusted
because they worked on a couple of hand-picked examples:

- **HTML tags** (`<br />`, etc.) in 12,793 reviews (6.3%) — corrupted
  tokens like `"getting.<br"`.
- **Amazon video-attachment placeholders** (`[[VIDEOID:<id>]]`) in 2,839
  reviews (1.4%) — produced long garbage tokens that would pollute word
  frequencies in topic modeling.

Both are stripped from the raw text before tokenization (not patched
onto the token list afterward), since letting spaCy's tagger see
corrupted text could subtly affect lemmatization/POS quality on the
words glued to the tag. A follow-up full-dataset check found one video
ID that wasn't pure hex, missed by the original pattern; widened the
regex to catch any alphanumeric ID.

## Full-dataset validation
- **204,013 reviews processed in 20.6 minutes** using `nlp.pipe()`
  batching (`batch_size=200`) rather than one `nlp()` call per row —
  benchmarked first and found batching cut the estimated runtime from
  ~25 min to ~17 min; actual run landed close to that once background
  system contention (unrelated stale processes) was cleared.
- **559 reviews (0.27%) end up with zero tokens** after cleaning —
  almost entirely very short/generic reviews ("Very well made", "using
  it") where every word happened to be a stopword. Not silently lost;
  confirmed and sampled directly.
- Random samples across the full dataset (not the same 2 examples reused
  daily) were manually inspected and verified correct.

## Output
`data/processed/hair_care_reviews_clean.csv` — the fully preprocessed
dataset. `clean_tokens` is JSON-encoded per row (a plain CSV can't store
a Python list natively); reload with:

```python
import pandas as pd, json
df = pd.read_csv("data/processed/hair_care_reviews_clean.csv")
df["clean_tokens"] = df["clean_tokens"].apply(json.loads)
```

Kept separate from `data/processed/hair_care_reviews.csv` (the
pre-tokenization joined/deduplicated version) so both stages remain
available — later steps may need the raw `text` rather than the cleaned
tokens (see the sentiment analysis note above).
