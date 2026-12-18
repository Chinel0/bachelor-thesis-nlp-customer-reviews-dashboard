# Products most affected by excluding suspicious reviews (5% threshold)

Source: `data/star_schema/fact_reviews.csv` (Isolation Forest flags, seed 42, column `is_suspicious_5pct`, 10,201 flagged reviews) joined with `data/star_schema/dim_product.csv`. No model was refitted. Computed on 2026-12-18.

Method:
- Products with at least 50 reviews: 464. None of them has all its reviews flagged.
- Per product: number of reviews, number flagged at 5%, mean rating with all reviews, mean rating without the flagged reviews, and the change (mean without flagged minus mean with all reviews, computed from unrounded means).
- Ranked by the absolute change in mean rating; top 5 kept.
- Sub-category names: `formulation` = Formulation, `tool` = Tools, `unit` = Wigs and extensions, `accessory` = Accessories, `generic_hair_mention` = Generic hair mention (as in `docs/decisions/dashboard_design.md`).
- Product names are shortened to at most 6 words; the ASIN identifies the product.

## Table

| Rank | Product (shortened) | ASIN | Sub-category | Reviews | Flagged at 5% | Mean rating, all reviews | Mean rating, without flagged | Change |
|---|---|---|---|---|---|---|---|---|
| 1 | Pantene Pro-V Truly Natural Co-Wash Conditioner | B00B1O8AYC | Formulation | 73 | 21 (28.8%) | 4.370 | 4.615 | +0.246 |
| 2 | Belifu Ionic Hair Straightener Brush | B07S5GYK14 | Tools | 333 | 72 (21.6%) | 4.174 | 4.368 | +0.194 |
| 3 | Splat Original Complete Hair Dye Kit | B001540XWK | Formulation | 206 | 54 (26.2%) | 3.427 | 3.618 | +0.191 |
| 4 | Rated Green Hibiscus Moisturizing Scalp Pack | B083PXJBVY | Formulation | 107 | 15 (14.0%) | 4.514 | 4.685 | +0.171 |
| 5 | Brazilian Virgin Hair Straight Bundle | B084JLBN7C | Wigs and extensions | 66 | 6 (9.1%) | 4.015 | 4.183 | +0.168 |

Unrounded changes: +0.245522, +0.193642, +0.191237, +0.170764, +0.168182.

## Notes

- Check: the Pantene Pro-V co-wash row matches the earlier result in `docs/results/step3_kpi_impact.md` and `docs/results/dashboard_scenarios.md` (4.370 to 4.615, +0.246, 21 of 73 flagged).
- In all five products the mean rating rises when the flagged reviews are excluded, so the flagged reviews of these products have lower ratings on average than the rest. The first product in the ranking where the mean rating falls is rank 7 (B01GJF555O, a hair straightener brush: 51 reviews, 6 flagged, 3.471 to 3.311, -0.159).
- Ranks 6 to 8 are close to rank 5 (changes of +0.164, -0.159 and +0.159), so the top 5 is not clearly separated from the next products.
- A change in a product's mean rating shows how much the flagged reviews pull that mean. It does not show that the new mean is more accurate: the flag is a statistical anomaly score, not confirmed fraud.
- Small products move more easily: Rank 5 changes by +0.168 with only 6 of 66 reviews excluded.
