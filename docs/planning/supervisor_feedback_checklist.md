# Supervisor feedback (Prof. Albrecht, Nov 2026): coding checklist

Source: supervisor e-mail on RQ4 and the evaluation of RQ1 to RQ3. This file tracks the coding and analysis tasks only. Writing tasks are the author's.

## Decisions applied (agreed by the author)

1. Terminology: the Isolation Forest output is "suspicious" / "flagged". Never "fake" or "fraudulent". The rater's labels are `rater_label` (suspicious / ambiguous / no_sign), kept apart from the model column `is_suspicious`.
2. "Top 100 flagged" means the 100 highest-scoring (most anomalous) reviews at contamination 0.01.
3. Round-1 labels are reused (mapping yes to suspicious, unsure to ambiguous, no to no_sign). No new blind export. The author's own file `data/processed/fake review.csv` is never modified.
4. Sentiment shares use reviews with a sentiment label (203,934) as the denominator.
5. "Most affected products": largest absolute change in mean rating, among products with at least 50 reviews.
6. Representative topic reviews: at least 8 cleaned tokens, no duplicate text.
7. CSVs the author edits in Excel: semicolon-delimited, UTF-8 with BOM.

## Checklist

- [x] 1. Rename terminology (code, columns, files, docs, board cards)
- [x] 2. Feature check and feature table -> `docs/results/step3_features.md`
- [x] 3. Threshold rule and results at 1 / 3 / 5% -> `docs/results/step3_thresholds.md`
- [x] 4. Blind manual-check export: skipped by decision 3 (round-1 labels reused)
- [x] 5. Analysis of the round-1 manual check -> `docs/results/step3_manual_check.md`
- [x] 6. KPI impact tables -> `docs/results/step3_kpi_impact.md`
- [x] 7. Topic interpretability file for the author to rate -> `docs/results/step2_topic_interpretability.md` and a CSV
- [x] 8. Dashboard scenarios -> `docs/results/dashboard_scenarios.md`
- [x] 9. Dashboard plan update, threshold selector, star schema re-export
- [x] 10. Model configuration sheet and evaluation procedures -> `docs/results/model_configurations.md`
- [ ] 11. Full notebook verification run (NOT DONE: drive C: had about 50 MB free and about 1.4 GB virtual memory; a 30-minute run risks truncated result files. Done instead: every cell compiles, static check finds no undefined or old names, each new cell was executed separately and reproduces the numbers in the result files). Run `jupyter nbconvert --to notebook --execute --inplace Customer_Review.ipynb` after freeing disk space.
