# Week 1 — Findings & Data Quality Notes
*(Friday task: document findings; note data quality issues)*

## Data source & format conversion

**Source**: Amazon Reviews 2023 (McAuley Lab, UCSD), All_Beauty category —
downloaded as two raw `.jsonl` files (one JSON object per line, UTF-8):

- `data/meta_All_Beauty.jsonl` — 112,590 product listings, ~213 MB.
  Nested fields per record: `main_category`, `title`, `average_rating`,
  `rating_number`, `features` (list), `description` (list), `price`,
  `images` (list of dicts), `videos` (list), `store`, `categories` (list),
  `details` (dict, inconsistent keys per product), `parent_asin`,
  `bought_together`.
- `data/All_Beauty.jsonl` — 701,528 reviews, ~327 MB. Fields per record:
  `rating`, `title`, `text`, `images` (list of dicts), `asin`,
  `parent_asin`, `user_id`, `timestamp` (epoch ms), `helpful_vote`,
  `verified_purchase`.

**Conversion to CSV** (`src/jsonl_to_csv.py`): streams both files line by
line (never loads the full ~540 MB into memory at once — a deliberate
choice given earlier memory issues on this machine) and writes flat CSVs:

- `images` and `videos` dropped entirely — not needed for NLP/sentiment
  work.
- `categories` dropped — checked and found empty (`[]`) for all 112,590
  products, so it carried no information.
- `features` and `description` (originally JSON string-lists) flattened
  into a single `" | "`-joined plain-text column each.
- `details` (a dict with **465 distinct keys** across the catalog, most
  under 20% coverage — far too sparse and inconsistent to expand into
  one column per key) was **not** kept as a raw JSON blob. Instead, the
  handful of genuinely useful attributes were extracted into their own
  plain columns — `brand` (64.0% coverage), `item_form` (28.8%),
  `hair_type` (23.7%), `material` (27.5%), `color` (10.2%), `unit_count`
  (21.2%), `manufacturer` (17.6%) — and the rest discarded.
- One Windows-specific bug hit along the way: `csv.field_size_limit(sys.maxsize)`
  overflowed (`OverflowError: Python int too large to convert to C long`)
  because Windows caps the C `long` type at 32-bit even in 64-bit Python.
  Fixed by using `2**31 - 1` instead.

**Result**: `data/meta_All_Beauty.csv` (112,592 rows incl. header, ~40 MB)
and `data/All_Beauty.csv` (701,529 rows incl. header, ~193 MB) — both
fully flat/scalar, loadable directly with `pd.read_csv()` with no further
JSON parsing needed. These are the files loaded at the top of
`Customer_Review.ipynb`.

## Scope decision
Filtering targets **scalp/styling hair-care** specifically, not body/facial
hair (removal, beard, eyebrow) or pet grooming products — both are common
false-positive sources in this dataset since "hair" is used generically
(pet fur, brush bristle material) or the product is about hair *removal*
rather than hair *care*.

## Filtering results (meta_All_Beauty, 112,590 products)
- **41,484 products (36.8%)** matched as hair-related.
- Breakdown: `unit` (wigs/extensions) 18,771 · `accessory` 10,497 ·
  `formulation` 5,206 · `generic_hair_mention` 4,965 · `tool` 2,045.
- 7,604 (18.3% of matched) additionally flagged as textured/curly-hair
  relevant.
- Keyword matching required two structural fixes to avoid systematic
  false negatives: (1) plural forms (`e?s?` suffix — otherwise "wig"
  wouldn't match "wigs", missing ~6,700 products for "hair extension"
  alone), and (2) compound words (`hairspray`, `haircare` — a trailing
  word-boundary would otherwise require "hair" to appear as a standalone
  word only).
- Two exclusion filters removed confirmed false positives: pet-grooming
  products (`is_pet_product`) and body/facial hair removal products
  (`is_body_facial_hair_removal`) — verified against sampled titles
  before adopting (e.g. "Cat Brush...for short and long hair" and
  "Sable Hair Nail Art Tool" were real false positives caught this way).
- **Known limitation**: matching is phrase-based and requires adjacent
  words, so some genuine hair products with non-adjacent phrasing (e.g.
  "Youth Hair 9A Malaysian Deep Wave 3 Bundles") fall into
  `generic_hair_mention` via the generic fallback rather than a specific
  category — this affects categorization detail, not inclusion.

## Review-side data quality (hair_care_reviews, joined via parent_asin)
- 206,225 reviews matched to filtered products (29.4% of all reviews).
- **Missing data** (Completeness issue): `title` 44 missing, `text` 79
  missing — negligible (<0.04%), no action taken.
- **Duplicates** (Uniqueness issue): 2,212 duplicate rows found.
  Investigated before dropping — every duplicate shared an identical
  `user_id` **and** identical `timestamp` to the millisecond alongside
  identical rating/title/text, which isn't plausible for two genuine
  independent review submissions. Confirmed as duplicate records in the
  raw data (not legitimate repeat reviews) and dropped. Final: **204,013
  reviews**.
- **Rating distribution**: strongly skewed toward 5 stars (117,610 —
  57.6%), with a smaller secondary peak at 1 star (31,546 — 15.5%) and
  much lower counts at 2–4 stars. Typical J-shaped pattern for review
  platforms (people are likelier to leave a review when very satisfied
  or very dissatisfied).
- **Review length**: median 19 words, mean ~32 words (right-skewed —
  a long tail of detailed reviews pulls the mean above the median), max
  1,619 words. Minimum is 0 words for some reviews (empty/whitespace-only
  text beyond just the 79 flagged as missing/NaN) — worth deciding during
  preprocessing whether to drop these.
- **Concentration**: reviews are highly concentrated in popular products —
  median product has only 2 reviews, but the top product has 1,365.

## Open decisions for later steps
- Whether to drop zero-length reviews before/during preprocessing.
- Whether `generic_hair_mention` products should be reviewed further or
  accepted as-is for the thesis's practical scope.
