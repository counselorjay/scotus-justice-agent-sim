# Rolling Benchmark V3 Baseline Results

Predeclared V3 baseline pass over the SCDB current-justice vote-side rolling benchmark.
All training rows precede the test fold decision year. SCDB vote and outcome labels are evaluation-only.

## Aggregate Scores

- `always_first_party`: 1936/3005 (64.43%)
- `always_second_party`: 1069/3005 (35.57%)
- `behavioral_interactions`: 1931/3005 (64.26%)
- `behavioral_scdb_strict`: 1931/3005 (64.26%)
- `global_prior`: 1936/3005 (64.43%)
- `justice_prior`: 1936/3005 (64.43%)

## Fold Deltas Vs Always First

- `always_second_party`: rolling_year_2020: -99, rolling_year_2021: -138, rolling_year_2022: -170, rolling_year_2023: -124, rolling_year_2024: -158, rolling_year_2025: -178
- `behavioral_interactions`: rolling_year_2020: -8, rolling_year_2021: +9, rolling_year_2022: -14, rolling_year_2023: +8, rolling_year_2024: -3, rolling_year_2025: +3
- `behavioral_scdb_strict`: rolling_year_2020: -8, rolling_year_2021: +9, rolling_year_2022: -14, rolling_year_2023: +8, rolling_year_2024: -3, rolling_year_2025: +3
- `global_prior`: rolling_year_2020: +0, rolling_year_2021: +0, rolling_year_2022: +0, rolling_year_2023: +0, rolling_year_2024: +0, rolling_year_2025: +0
- `justice_prior`: rolling_year_2020: +0, rolling_year_2021: +0, rolling_year_2022: +0, rolling_year_2023: +0, rolling_year_2024: +0, rolling_year_2025: +0

## Promotion Guard

- Rule: candidate must beat always_first_party by at least one vote on every V3 rolling fold.
- Robust null beaters: none.
