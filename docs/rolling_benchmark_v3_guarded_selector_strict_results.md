# Rolling Benchmark V3 Guarded Selector Results

Null-default guarded selector over earlier-fold switch opportunities.
The selector starts from always-first and switches only when an earlier-fold rule passes support, precision, and net-gain gates.

## Aggregate Score

- `guarded_selector`: 1936/3005 (64.43%)

## Fold Results

- `rolling_year_2020`: 273/447 (61.07%), delta +0, switches 0, sources always_first_party: 447
- `rolling_year_2021`: 306/474 (64.56%), delta +0, switches 0, sources always_first_party: 474
- `rolling_year_2022`: 320/470 (68.09%), delta +0, switches 0, sources always_first_party: 470
- `rolling_year_2023`: 327/530 (61.70%), delta +0, switches 0, sources always_first_party: 530
- `rolling_year_2024`: 357/556 (64.21%), delta +0, switches 0, sources always_first_party: 556
- `rolling_year_2025`: 353/528 (66.86%), delta +0, switches 0, sources always_first_party: 528

## Promotion Guard

- Rule: selector must beat always_first_party by at least one vote on every V3 rolling fold.
- Passed: false.
