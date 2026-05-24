# Rolling Benchmark V3 Structured Sweep Results

Fold-level regularized structured-feature sweep over the SCDB current-justice vote-side benchmark.
Each candidate trains on prior rolling years only and predicts the next decision year.

## Aggregate Scores

- `case_both_only`: 1759/3005 (58.54%)
- `case_global_only`: 1599/3005 (53.21%)
- `case_interaction_only`: 1793/3005 (59.67%)
- `full`: 1723/3005 (57.34%)
- `issue_only`: 1696/3005 (56.44%)
- `justice_issue_only`: 1684/3005 (56.04%)
- `justice_lower_only`: 1800/3005 (59.90%)
- `justice_only`: 1679/3005 (55.87%)
- `lower_only`: 1821/3005 (60.60%)
- `no_case_features`: 1795/3005 (59.73%)

## Fold Deltas Vs Always First

- `case_both_only`: rolling_year_2020: -56, rolling_year_2021: +7, rolling_year_2022: -49, rolling_year_2023: -18, rolling_year_2024: +17, rolling_year_2025: -78
- `case_global_only`: rolling_year_2020: -91, rolling_year_2021: -6, rolling_year_2022: -66, rolling_year_2023: -30, rolling_year_2024: +18, rolling_year_2025: -162
- `case_interaction_only`: rolling_year_2020: -45, rolling_year_2021: -10, rolling_year_2022: -31, rolling_year_2023: -14, rolling_year_2024: +4, rolling_year_2025: -47
- `full`: rolling_year_2020: -49, rolling_year_2021: +3, rolling_year_2022: -54, rolling_year_2023: -9, rolling_year_2024: +3, rolling_year_2025: -107
- `issue_only`: rolling_year_2020: -38, rolling_year_2021: -5, rolling_year_2022: -68, rolling_year_2023: -10, rolling_year_2024: -29, rolling_year_2025: -90
- `justice_issue_only`: rolling_year_2020: -27, rolling_year_2021: -11, rolling_year_2022: -66, rolling_year_2023: -17, rolling_year_2024: -24, rolling_year_2025: -107
- `justice_lower_only`: rolling_year_2020: -50, rolling_year_2021: -8, rolling_year_2022: -39, rolling_year_2023: -16, rolling_year_2024: -4, rolling_year_2025: -19
- `justice_only`: rolling_year_2020: -32, rolling_year_2021: +0, rolling_year_2022: -47, rolling_year_2023: +0, rolling_year_2024: +0, rolling_year_2025: -178
- `lower_only`: rolling_year_2020: -54, rolling_year_2021: -5, rolling_year_2022: -33, rolling_year_2023: -15, rolling_year_2024: -3, rolling_year_2025: -5
- `no_case_features`: rolling_year_2020: -26, rolling_year_2021: +7, rolling_year_2022: -48, rolling_year_2023: -20, rolling_year_2024: -10, rolling_year_2025: -44

## Promotion Guard

- Rule: candidate must beat always_first_party by at least one vote on every V3 rolling fold.
- Robust null beaters: none.
