# Rolling Benchmark V3 Guarded Selector Results

Null-default guarded selector over earlier-fold switch opportunities.
The selector starts from always-first and switches only when an earlier-fold rule passes support, precision, and net-gain gates.

## Aggregate Score

- `guarded_selector`: 1871/3005 (62.26%)

## Fold Results

- `rolling_year_2020`: 273/447 (61.07%), delta +0, switches 0, sources always_first_party: 447
- `rolling_year_2021`: 298/474 (62.87%), delta -8, switches 16, sources always_first_party: 458, case_global_only: 3, case_interaction_only: 4, justice_issue_only: 9
- `rolling_year_2022`: 293/470 (62.34%), delta -27, switches 79, sources always_first_party: 391, behavioral_scdb_strict: 9, case_both_only: 15, case_interaction_only: 10, full: 14, justice_lower_only: 1, justice_only: 4, no_case_features: 26
- `rolling_year_2023`: 317/530 (59.81%), delta -10, switches 42, sources always_first_party: 488, case_both_only: 3, case_global_only: 18, case_interaction_only: 10, justice_issue_only: 2, lower_only: 3, no_case_features: 6
- `rolling_year_2024`: 356/556 (64.03%), delta -1, switches 15, sources always_first_party: 541, behavioral_scdb_strict: 1, case_both_only: 1, case_interaction_only: 1, justice_lower_only: 5, lower_only: 4, no_case_features: 3
- `rolling_year_2025`: 334/528 (63.26%), delta -19, switches 59, sources always_first_party: 469, case_global_only: 18, case_interaction_only: 6, full: 13, justice_lower_only: 5, lower_only: 9, no_case_features: 8

## Promotion Guard

- Rule: selector must beat always_first_party by at least one vote on every V3 rolling fold.
- Passed: false.
