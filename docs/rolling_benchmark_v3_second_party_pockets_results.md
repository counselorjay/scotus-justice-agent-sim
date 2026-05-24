# Rolling Benchmark V3 Second-Party Pocket Results

Null-default pocket model using only prior-year SCDB predecision feature labels.
The model predicts second-party only when a historical feature pocket clears support, rate, and net-gain gates.

## Aggregate Score

- `second_party_pockets`: 1867/3005 (62.13%)

## Fold Results

- `rolling_year_2020`: 268/447 (59.96%), delta -5, switches 89
- `rolling_year_2021`: 287/474 (60.55%), delta -19, switches 89
- `rolling_year_2022`: 318/470 (67.66%), delta -2, switches 92
- `rolling_year_2023`: 293/530 (55.28%), delta -34, switches 158
- `rolling_year_2024`: 350/556 (62.95%), delta -7, switches 83
- `rolling_year_2025`: 351/528 (66.48%), delta -2, switches 70

## Promotion Guard

- Rule: candidate must beat always_first_party by at least one vote on every V3 rolling fold.
- Passed: false.
