# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 387 (88.15%)
- Cases with both merits sides: 348 (79.27%)
- Cases with any merits side: 371 (84.51%)
- Cases with amicus text: 375 (85.42%)
- Total predecision text chars: 668453743

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 64/64 matched (100.00%), 58 merits-pair (90.62%)
- `2022`: 58/58 matched (100.00%), 53 merits-pair (91.38%)
- `2023`: 57/59 matched (96.61%), 53 merits-pair (89.83%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 74/86 matched (86.05%), 66 merits-pair (76.74%)
- `10`: 15/15 matched (100.00%), 14 merits-pair (93.33%)
- `11`: 6/6 matched (100.00%), 0 merits-pair (0.00%)
- `12`: 8/9 matched (88.89%), 8 merits-pair (88.89%)
- `13`: 6/6 matched (100.00%), 5 merits-pair (83.33%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 68/75 matched (90.67%), 59 merits-pair (78.67%)
- `3`: 27/31 matched (87.10%), 25 merits-pair (80.65%)
- `4`: 16/17 matched (94.12%), 15 merits-pair (88.24%)
- `5`: 8/8 matched (100.00%), 6 merits-pair (75.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 14/14 matched (100.00%), 14 merits-pair (100.00%)
- `8`: 97/111 matched (87.39%), 92 merits-pair (82.88%)
- `9`: 39/51 matched (76.47%), 36 merits-pair (70.59%)
- `unknown`: 3/3 matched (100.00%), 3 merits-pair (100.00%)

## By Justice

- `amy_coney_barrett`: 242/294 matched (82.31%), 220 merits-pair (74.83%)
- `brett_kavanaugh`: 378/430 matched (87.91%), 339 merits-pair (78.84%)
- `clarence_thomas`: 387/439 matched (88.15%), 348 merits-pair (79.27%)
- `elena_kagan`: 386/438 matched (88.13%), 347 merits-pair (79.22%)
- `john_roberts`: 387/439 matched (88.15%), 348 merits-pair (79.27%)
- `ketanji_brown_jackson`: 126/178 matched (70.79%), 117 merits-pair (65.73%)
- `neil_gorsuch`: 386/437 matched (88.33%), 347 merits-pair (79.41%)
- `samuel_alito`: 385/436 matched (88.30%), 346 merits-pair (79.36%)
- `sonia_sotomayor`: 386/438 matched (88.13%), 348 merits-pair (79.45%)

## Side Balance

- Petitioner merits count: 349
- Respondent merits count: 370
- Petitioner-only merits count: 1
- Respondent-only merits count: 22

## Warnings

- `low_term_merits_pair_coverage`: 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: none

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
