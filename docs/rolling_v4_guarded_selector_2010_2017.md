# Rolling Benchmark V3 Guarded Selector Results

Null-default guarded selector over earlier-fold switch opportunities.
The selector starts from always-first and switches only when an earlier-fold rule passes support, precision, and net-gain gates.

## Aggregate Score

- `guarded_selector`: 1674/2656 (63.03%)

## Fold Results

- `rolling_year_2012`: 221/373 (59.25%), delta +0, switches 0, sources always_first_party: 373
- `rolling_year_2013`: 243/416 (58.41%), delta -18, switches 44, sources always_first_party: 372, behavioral_scdb_strict: 44
- `rolling_year_2014`: 244/361 (67.59%), delta +1, switches 21, sources always_first_party: 340, behavioral_scdb_strict: 21
- `rolling_year_2015`: 241/360 (66.94%), delta -2, switches 6, sources always_first_party: 354, behavioral_scdb_strict: 6
- `rolling_year_2016`: 210/381 (55.12%), delta +2, switches 2, sources always_first_party: 379, behavioral_scdb_strict: 2
- `rolling_year_2017`: 267/352 (75.85%), delta +0, switches 0, sources always_first_party: 352
- `rolling_year_2018`: 248/413 (60.05%), delta +0, switches 2, sources always_first_party: 411, behavioral_scdb_strict: 2

## Promotion Guard

- Rule: selector must beat always_first_party by at least one vote on every V3 rolling fold.
- Passed: false.
