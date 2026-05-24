# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 377 (85.88%)
- Cases with both merits sides: 340 (77.45%)
- Cases with any merits side: 363 (82.69%)
- Cases with amicus text: 366 (83.37%)
- Total predecision text chars: 638530940

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 64/64 matched (100.00%), 58 merits-pair (90.62%)
- `2022`: 58/58 matched (100.00%), 53 merits-pair (91.38%)
- `2023`: 47/59 matched (79.66%), 45 merits-pair (76.27%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 72/86 matched (83.72%), 64 merits-pair (74.42%)
- `10`: 15/15 matched (100.00%), 14 merits-pair (93.33%)
- `11`: 5/6 matched (83.33%), 0 merits-pair (0.00%)
- `12`: 8/9 matched (88.89%), 8 merits-pair (88.89%)
- `13`: 6/6 matched (100.00%), 5 merits-pair (83.33%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 67/75 matched (89.33%), 58 merits-pair (77.33%)
- `3`: 27/31 matched (87.10%), 25 merits-pair (80.65%)
- `4`: 16/17 matched (94.12%), 15 merits-pair (88.24%)
- `5`: 7/8 matched (87.50%), 5 merits-pair (62.50%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 14/14 matched (100.00%), 14 merits-pair (100.00%)
- `8`: 93/111 matched (83.78%), 89 merits-pair (80.18%)
- `9`: 38/51 matched (74.51%), 35 merits-pair (68.63%)
- `unknown`: 3/3 matched (100.00%), 3 merits-pair (100.00%)

## By Justice

- `amy_coney_barrett`: 232/294 matched (78.91%), 212 merits-pair (72.11%)
- `brett_kavanaugh`: 368/430 matched (85.58%), 331 merits-pair (76.98%)
- `clarence_thomas`: 377/439 matched (85.88%), 340 merits-pair (77.45%)
- `elena_kagan`: 376/438 matched (85.84%), 339 merits-pair (77.40%)
- `john_roberts`: 377/439 matched (85.88%), 340 merits-pair (77.45%)
- `ketanji_brown_jackson`: 117/178 matched (65.73%), 110 merits-pair (61.80%)
- `neil_gorsuch`: 376/437 matched (86.04%), 339 merits-pair (77.57%)
- `samuel_alito`: 375/436 matched (86.01%), 338 merits-pair (77.52%)
- `sonia_sotomayor`: 376/438 matched (85.84%), 340 merits-pair (77.63%)

## Side Balance

- Petitioner merits count: 341
- Respondent merits count: 362
- Petitioner-only merits count: 1
- Respondent-only merits count: 22

## Warnings

- `low_term_merits_pair_coverage`: 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: none

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
