"""Convert the raw Amazon Reviews 2023 JSONL files (meta + reviews) to CSV.

Streams line by line so the ~213MB meta file and ~327MB review file never need
to be fully loaded into memory. images/videos are dropped (not needed for
NLP/sentiment work). categories is dropped too - it's an empty list for every
product in this dataset. features/description are flattened from string
lists into a single " | "-joined text column. details is a dict with 465
inconsistent keys across the catalog (most under 20% coverage), so instead of
keeping it as one JSON blob, the handful of genuinely useful attributes are
pulled out into their own plain columns (brand, item_form, hair_type,
material, color, unit_count, manufacturer) and the rest is dropped.
"""

import csv
import json

DETAIL_KEYS = {
    "brand": "Brand",
    "item_form": "Item Form",
    "hair_type": "Hair Type",
    "material": "Material",
    "color": "Color",
    "unit_count": "Unit Count",
    "manufacturer": "Manufacturer",
}

META_FIELDS = [
    "main_category", "title", "average_rating", "rating_number", "features",
    "description", "price", "store", "parent_asin", "bought_together",
    *DETAIL_KEYS.keys(),
]

REVIEW_FIELDS = [
    "rating", "title", "text", "asin", "parent_asin", "user_id",
    "timestamp", "helpful_vote", "verified_purchase",
]


def meta_row(record: dict) -> dict:
    row = {}
    for key in ("main_category", "title", "average_rating", "rating_number",
                "price", "store", "parent_asin", "bought_together"):
        row[key] = record.get(key)
    row["features"] = " | ".join(record.get("features") or [])
    row["description"] = " | ".join(record.get("description") or [])
    details = record.get("details") or {}
    for col, detail_key in DETAIL_KEYS.items():
        row[col] = details.get(detail_key)
    return row


def review_row(record: dict) -> dict:
    return {key: record.get(key) for key in REVIEW_FIELDS}


def convert(jsonl_path: str, csv_path: str, fields: list[str], row_fn) -> None:
    csv.field_size_limit(2**31 - 1)
    with open(jsonl_path, "r", encoding="utf-8") as fin, \
         open(csv_path, "w", encoding="utf-8", newline="") as fout:
        writer = csv.DictWriter(fout, fieldnames=fields)
        writer.writeheader()
        for i, line in enumerate(fin, 1):
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            writer.writerow(row_fn(record))
            if i % 100000 == 0:
                print(f"  ...{i} rows written")


if __name__ == "__main__":
    convert(
        r"data/meta_All_Beauty.jsonl/meta_All_Beauty.jsonl",
        r"data/meta_All_Beauty.csv",
        META_FIELDS,
        meta_row,
    )
    print("Meta file done: data/meta_All_Beauty.csv")

    convert(
        r"data/All_Beauty.jsonl/All_Beauty.jsonl",
        r"data/All_Beauty.csv",
        REVIEW_FIELDS,
        review_row,
    )
    print("Reviews file done: data/All_Beauty.csv")
