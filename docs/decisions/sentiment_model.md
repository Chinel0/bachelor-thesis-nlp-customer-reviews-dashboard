# Decision: Sentiment Analysis Model(s)

**Date:** 2026-10-07
**Status:** Decided — models selected. Implementation (running the models) not yet started.

## Decision

Two transformer-based models are used, not one. Rule-based/lexicon methods
(VADER and similar) are ruled out entirely: the supervisor requires a
trained machine learning model, and a lexicon scorer does not qualify as
one regardless of how well it performs.

1. **Main model: `cardiffnlp/twitter-roberta-base-sentiment-latest`**
   Used to answer RQ3 (text sentiment vs. star-rating mismatch) and as
   the primary sentiment signal throughout the thesis.
2. **Comparison model: `nlptown/bert-base-multilingual-uncased-sentiment`**
   Used as a contrast point for RQ1 (which techniques are suitable), not
   as the main sentiment signal.

## Reasons

- The literature review cites **Abaiyan et al. (2026)**, who show that
  star ratings are unreliable as sentiment ground truth and should not
  be treated as such. Since RQ3 specifically compares text sentiment
  against star ratings, the main model must not be derived from or
  dependent on rating behavior — it needs to be an independent signal.
  `cardiffnlp` was trained on human-labeled sentiment (not on ratings),
  which is why Abaiyan et al. used a model from the same family, and why
  it is the right choice for the main/independent role here.
- Review text is short and informal (median 9 tokens after the Week 2
  preprocessing pipeline — see `notebooks/week2.md`), which matches
  `cardiffnlp`'s training domain (tweets) far better than a model
  trained on longer, more formal text.
- `cardiffnlp` has a **neutral** class. This matters directly for this
  dataset, since many reviews are mixed-sentiment or purely factual
  rather than clearly positive or negative.
- `nlptown` was trained on product reviews **using star ratings as
  labels**. That makes it a reasonable contrast model for RQ1, but its
  predictions partly imitate rating behavior by construction — which is
  exactly why it is unsuitable as the model used to measure rating/text
  mismatch (it would be somewhat circular for that specific purpose).
- `distilbert-base-uncased-finetuned-sst-2-english` (the most commonly
  cited default sentiment model) was considered and rejected: it has no
  neutral class, and it was trained on movie review sentences rather
  than short product-review text.

## Technical notes (flagged, not yet resolved — decision unchanged)

These don't change the model choice, but need a decision before
implementation:

1. **Input length limit.** Both models are transformer-based with a
   512-subword-token limit. Sentiment analysis is meant to run on the
   **raw, unprocessed review text** (`hair_reviews["text"]`), not the
   cleaned/lemmatized `clean_tokens` from Week 2 — that pipeline was
   explicitly built for topic modeling and documented as not
   necessarily appropriate for sentiment (see `notebooks/week2.md`).
   Raw review length (Week 1 findings) has a mean of ~32 words and a
   max of 1,619 words — well past 512 subword tokens for the longest
   reviews, so some reviews will need truncation. This is a real risk
   given how much this project's methodology has already emphasized
   negation sensitivity: if truncation cuts off the end of a review,
   and the negation or reversal ("...but overall I would not
   recommend") sits near the end, truncating could flip the apparent
   sentiment.

   **Mechanism found during the Oct 7 sample test:** `truncation=True`
   alone is not sufficient for `cardiffnlp`'s tokenizer — its
   `model_max_length` isn't set correctly, so without an explicit
   `max_length`, truncation silently did nothing and the pipeline
   crashed (`RuntimeError: index 514 is out of bounds...`) on a long
   review instead of truncating it. Fixed by passing `max_length=512`
   explicitly alongside `truncation=True`. This is now confirmed
   working (see `Customer_Review.ipynb`, Week 3 section) — the
   *mechanism* for truncation is resolved.

   **Open item — one step remaining:**
   Count how many reviews in the *full* 204,013-review dataset actually
   exceed 512 subword tokens once tokenized — the true scale of the
   problem isn't known yet (raw word count isn't the same as subword
   token count, and the Oct 7 sample was only 22 reviews, 2 of which
   were deliberately chosen as the longest in the dataset — not a
   representative rate). Based on that full-dataset count, decide
   between default truncation (keep-first-512, now confirmed working)
   and a keep-head-and-tail strategy (e.g., first N + last N subword
   tokens) that preserves end-of-review reversals like the example
   above. Not needed for further sample testing, but before the model
   is run on the full dataset.
2. **Label formats differ between the two models**, and will need
   normalizing before comparison:
   - `cardiffnlp` outputs `negative` / `neutral` / `positive` with a
     probability score per class.
   - `nlptown` outputs string labels like `"1 star"` through
     `"5 stars"`, which need parsing into a numeric 1–5 scale.
   Comparing the two directly will require mapping one or both onto a
   shared scale (see Comparison Plan below).
3. **CPU runtime.** No GPU is available in this project's setup, and
   this machine has had throttling/performance issues before (see
   earlier Week 2 pipeline work). Running **two** full BERT-sized models
   (RoBERTa-base ≈125M params; multilingual BERT-base ≈178M params, the
   larger multilingual vocabulary adds overhead) across 204,013 reviews
   each is a materially bigger compute job than the spaCy preprocessing
   pipeline was — realistically multiple hours per model, not minutes,
   and roughly double that if both run on the full dataset. As with the
   spaCy pipeline, a timed pilot run on a small sample (e.g. 2,000–5,000
   reviews) before committing to a full run is strongly recommended to
   get a real estimate rather than assuming it'll be fine.
4. **Scope — decided.** `nlptown` does not run on the full 204,013
   reviews. It only runs on two small sets: the ~200-review hand-labeled
   sample (shared with `cardiffnlp`, see Comparison Plan step 1) and a
   separate, smaller random sample used for the rating-mismatch
   comparison (step 4). This removes most of the double-compute concern
   raised above — only `cardiffnlp` needs a full-dataset run.

## Comparison Plan (outline only — no implementation yet)

Four-part comparison, covering both RQ1 and RQ3. Note that only step 1
measures accuracy against real ground truth — steps 2–4 measure
agreement or mismatch between signals, not correctness, since neither
model output nor the star rating is treated as ground truth on its own
(per Abaiyan et al., 2026 — see Reasons above).

1. **Ground truth — hand-labeled sample (the main evidence for RQ1).**
   A stratified sample of ~200 reviews (40 per star level, 1–5) is
   manually labeled from the review text alone, without looking at the
   star rating, to avoid anchoring the label to it. Both `cardiffnlp`
   and `nlptown` are then scored against these hand labels using
   accuracy and macro F1. This is the only step that actually measures
   which model is more *accurate*, rather than how much two uncertain
   signals agree with each other. Abaiyan et al. (2026) used the same
   approach at larger scale (1,000 manually labeled reviews).
2. **Model-vs-model agreement.** Reduce both models' output to the same
   3-class scale (`negative` / `neutral` / `positive`) — `cardiffnlp`
   already outputs this natively; `nlptown`'s 1–5 star output would be
   collapsed (e.g., 1–2 stars → negative, 3 → neutral, 4–5 → positive).
   Compute raw agreement rate and a confusion-matrix-style breakdown to
   see where and how the two models disagree, not just how often. This
   is an **agreement** measure, not an accuracy measure.
3. **Main model vs. star rating — rating-text mismatch (RQ3).** Measure
   how often `cardiffnlp`'s predicted sentiment diverges from the
   review's actual star rating — this is the core "text sentiment vs.
   KPI" mismatch metric the thesis needs. This is a **mismatch**
   measure, not an accuracy measure — a divergence from the star rating
   is not, by itself, evidence the model is wrong, since the rating
   itself isn't ground truth.
4. **Comparison model vs. star rating — rating-text mismatch.** Run the
   same mismatch measurement for `nlptown` against actual star rating,
   using the smaller random sample described in the Scope note above
   (not the full dataset). The expectation (worth stating explicitly,
   and checking) is that `nlptown` will track star ratings much more
   closely than `cardiffnlp` does, since it was trained on
   rating-derived labels — which would itself support the methodological
   argument for why `nlptown` isn't used as the main model for RQ3's
   independence requirement. Also a **mismatch** measure, not accuracy.

Together, these four steps let RQ1 (technique suitability — via actual
accuracy against hand labels, plus model-vs-model agreement patterns)
and RQ3 (rating interpretability — via each model's mismatch rate
against actual ratings) be answered from one coherent analysis rather
than disconnected exercises.

## Open item

Full citation details for Abaiyan et al. (2026) are not yet tracked in
Zotero. `docs/literature/references.bib` is an export from Zotero (see
its header comment) and shouldn't be hand-edited — add the entry to the
Zotero library and re-export to refresh the `.bib` file, rather than
editing it directly. The full entry (ready to add) is below for
convenience:

```bibtex
@misc{abaiyan2026fault,
  title  = {Fault of Our Stars: Behavioral Drivers of Rating-Sentiment Incongruence},
  author = {Abaiyan, Ramanaish and Sutharsan, Ruththiragayan and Amantha, Kusal and Krishnathas, Anusan and Rauff, Asma and Sriyathurshan, Kovindarajah and Narasinghe, Patalee and Munasinghe, Nirasha and de Silva, Nisansa and Wickramanayake, Sandareka},
  year   = {2026},
  eprint = {2606.25518},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL}
}
```
