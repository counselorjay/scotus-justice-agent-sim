# Rolling Benchmark V3 Second-Party Pocket Results

Null-default pocket model using only prior-year SCDB predecision feature labels.
The model predicts second-party only when a historical feature pocket clears support, rate, and net-gain gates.

## Aggregate Score

- `second_party_pockets`: 1660/2656 (62.50%)

## Fold Results

- `rolling_year_2012`: 217/373 (58.18%), delta -4, switches 110
- `rolling_year_2013`: 264/416 (63.46%), delta +3, switches 101
- `rolling_year_2014`: 209/361 (57.89%), delta -34, switches 118
- `rolling_year_2015`: 235/360 (65.28%), delta -8, switches 60
- `rolling_year_2016`: 221/381 (58.01%), delta +13, switches 87
- `rolling_year_2017`: 250/352 (71.02%), delta -17, switches 49
- `rolling_year_2018`: 264/413 (63.92%), delta +16, switches 70

## Promotion Guard

- Rule: candidate must beat always_first_party by at least one vote on every V3 rolling fold.
- Passed: false.
