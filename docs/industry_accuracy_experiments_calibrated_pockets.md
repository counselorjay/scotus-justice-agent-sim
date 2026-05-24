# Rolling Benchmark V3 Calibrated Pocket Results

Null-default second-party pocket model with prior-year stability calibration.
A pocket must clear aggregate support/rate/net gates and show positive net performance across prior decision years before switching.

## Aggregate Score

- `calibrated_pockets`: 1923/3005 (63.99%)

## Fold Results

- `rolling_year_2020`: 273/447 (61.07%), delta +0, switches 0, eligible rules 0
- `rolling_year_2021`: 290/474 (61.18%), delta -16, switches 48, eligible rules 3
- `rolling_year_2022`: 325/470 (69.15%), delta +5, switches 63, eligible rules 11
- `rolling_year_2023`: 320/530 (60.38%), delta -7, switches 73, eligible rules 14
- `rolling_year_2024`: 356/556 (64.03%), delta -1, switches 41, eligible rules 11
- `rolling_year_2025`: 359/528 (67.99%), delta +6, switches 10, eligible rules 10

## Promotion Guard

- Rule: candidate must beat always_first_party by at least one vote on every V3 rolling fold.
- Passed: false.
