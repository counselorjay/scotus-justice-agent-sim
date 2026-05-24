# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 367 (83.60%)
- Cases with both merits sides: 330 (75.17%)
- Cases with any merits side: 353 (80.41%)
- Cases with amicus text: 356 (81.09%)
- Total predecision text chars: 613099613

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 64/64 matched (100.00%), 58 merits-pair (90.62%)
- `2022`: 58/58 matched (100.00%), 53 merits-pair (91.38%)
- `2023`: 37/59 matched (62.71%), 35 merits-pair (59.32%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 69/86 matched (80.23%), 61 merits-pair (70.93%)
- `10`: 14/15 matched (93.33%), 13 merits-pair (86.67%)
- `11`: 5/6 matched (83.33%), 0 merits-pair (0.00%)
- `12`: 8/9 matched (88.89%), 8 merits-pair (88.89%)
- `13`: 6/6 matched (100.00%), 5 merits-pair (83.33%)
- `14`: 4/4 matched (100.00%), 3 merits-pair (75.00%)
- `2`: 66/75 matched (88.00%), 57 merits-pair (76.00%)
- `3`: 26/31 matched (83.87%), 24 merits-pair (77.42%)
- `4`: 16/17 matched (94.12%), 15 merits-pair (88.24%)
- `5`: 6/8 matched (75.00%), 4 merits-pair (50.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 13/14 matched (92.86%), 13 merits-pair (92.86%)
- `8`: 91/111 matched (81.98%), 87 merits-pair (78.38%)
- `9`: 38/51 matched (74.51%), 35 merits-pair (68.63%)
- `unknown`: 3/3 matched (100.00%), 3 merits-pair (100.00%)

## By Justice

- `amy_coney_barrett`: 222/294 matched (75.51%), 202 merits-pair (68.71%)
- `brett_kavanaugh`: 358/430 matched (83.26%), 321 merits-pair (74.65%)
- `clarence_thomas`: 367/439 matched (83.60%), 330 merits-pair (75.17%)
- `elena_kagan`: 366/438 matched (83.56%), 329 merits-pair (75.11%)
- `john_roberts`: 367/439 matched (83.60%), 330 merits-pair (75.17%)
- `ketanji_brown_jackson`: 107/178 matched (60.11%), 100 merits-pair (56.18%)
- `neil_gorsuch`: 366/437 matched (83.75%), 329 merits-pair (75.29%)
- `samuel_alito`: 366/436 matched (83.94%), 329 merits-pair (75.46%)
- `sonia_sotomayor`: 366/438 matched (83.56%), 330 merits-pair (75.34%)

## Side Balance

- Petitioner merits count: 331
- Respondent merits count: 352
- Petitioner-only merits count: 1
- Respondent-only merits count: 22

## Warnings

- `low_term_merits_pair_coverage`: 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: none

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
