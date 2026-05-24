# Rolling Benchmark V4 Calibrated Pocket Hypothesis Results

Null-default second-party pocket model with prior-year stability calibration.
A pocket must clear aggregate support/rate/net gates and show positive net performance across prior decision years before switching.

## Aggregate Score

- `calibrated_pockets`: 1692/2656 (63.70%)

## Fold Results

- `rolling_year_2012`: 221/373 (59.25%), delta +0, switches 0, eligible rules 0
- `rolling_year_2013`: 265/416 (63.70%), delta +4, switches 10, eligible rules 1
- `rolling_year_2014`: 236/361 (65.37%), delta -7, switches 61, eligible rules 4
- `rolling_year_2015`: 247/360 (68.61%), delta +4, switches 34, eligible rules 5
- `rolling_year_2016`: 209/381 (54.86%), delta +1, switches 35, eligible rules 3
- `rolling_year_2017`: 265/352 (75.28%), delta -2, switches 16, eligible rules 2
- `rolling_year_2018`: 249/413 (60.29%), delta +1, switches 7, eligible rules 1

## Promotion Guard

- Rule: candidate must beat always_first_party by at least one vote on every V4 rolling fold.
- Passed: false.
