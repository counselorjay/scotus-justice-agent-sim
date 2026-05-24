# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 347 (79.04%)
- Cases with both merits sides: 311 (70.84%)
- Cases with any merits side: 334 (76.08%)
- Cases with amicus text: 336 (76.54%)
- Total predecision text chars: 553012318

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 64/64 matched (100.00%), 58 merits-pair (90.62%)
- `2022`: 50/58 matched (86.21%), 45 merits-pair (77.59%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 68/86 matched (79.07%), 60 merits-pair (69.77%)
- `10`: 14/15 matched (93.33%), 13 merits-pair (86.67%)
- `11`: 5/6 matched (83.33%), 0 merits-pair (0.00%)
- `12`: 8/9 matched (88.89%), 8 merits-pair (88.89%)
- `13`: 5/6 matched (83.33%), 4 merits-pair (66.67%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 60/75 matched (80.00%), 52 merits-pair (69.33%)
- `3`: 25/31 matched (80.65%), 23 merits-pair (74.19%)
- `4`: 13/17 matched (76.47%), 12 merits-pair (70.59%)
- `5`: 6/8 matched (75.00%), 4 merits-pair (50.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 11/14 matched (78.57%), 11 merits-pair (78.57%)
- `8`: 88/111 matched (79.28%), 84 merits-pair (75.68%)
- `9`: 35/51 matched (68.63%), 32 merits-pair (62.75%)
- `unknown`: 3/3 matched (100.00%), 3 merits-pair (100.00%)

## By Justice

- `amy_coney_barrett`: 202/294 matched (68.71%), 183 merits-pair (62.24%)
- `brett_kavanaugh`: 338/430 matched (78.60%), 302 merits-pair (70.23%)
- `clarence_thomas`: 347/439 matched (79.04%), 311 merits-pair (70.84%)
- `elena_kagan`: 346/438 matched (79.00%), 310 merits-pair (70.78%)
- `john_roberts`: 347/439 matched (79.04%), 311 merits-pair (70.84%)
- `ketanji_brown_jackson`: 88/178 matched (49.44%), 82 merits-pair (46.07%)
- `neil_gorsuch`: 346/437 matched (79.18%), 310 merits-pair (70.94%)
- `samuel_alito`: 346/436 matched (79.36%), 310 merits-pair (71.10%)
- `sonia_sotomayor`: 346/438 matched (79.00%), 311 merits-pair (71.00%)

## Side Balance

- Petitioner merits count: 312
- Respondent merits count: 333
- Petitioner-only merits count: 1
- Respondent-only merits count: 22

## Warnings

- `low_term_merits_pair_coverage`: 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: none

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
