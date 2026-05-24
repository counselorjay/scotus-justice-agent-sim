# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 257 (58.54%)
- Cases with both merits sides: 227 (51.71%)
- Cases with any merits side: 247 (56.26%)
- Cases with amicus text: 246 (56.04%)
- Total predecision text chars: 398214506

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 19/64 matched (29.69%), 14 merits-pair (21.88%)
- `2022`: 5/58 matched (8.62%), 5 merits-pair (8.62%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 50/86 matched (58.14%), 42 merits-pair (48.84%)
- `10`: 11/15 matched (73.33%), 10 merits-pair (66.67%)
- `11`: 3/6 matched (50.00%), 0 merits-pair (0.00%)
- `12`: 6/9 matched (66.67%), 6 merits-pair (66.67%)
- `13`: 4/6 matched (66.67%), 3 merits-pair (50.00%)
- `14`: 3/4 matched (75.00%), 2 merits-pair (50.00%)
- `2`: 41/75 matched (54.67%), 35 merits-pair (46.67%)
- `3`: 19/31 matched (61.29%), 18 merits-pair (58.06%)
- `4`: 11/17 matched (64.71%), 10 merits-pair (58.82%)
- `5`: 5/8 matched (62.50%), 3 merits-pair (37.50%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 5/14 matched (35.71%), 5 merits-pair (35.71%)
- `8`: 65/111 matched (58.56%), 62 merits-pair (55.86%)
- `9`: 31/51 matched (60.78%), 28 merits-pair (54.90%)
- `unknown`: 1/3 matched (33.33%), 1 merits-pair (33.33%)

## By Justice

- `amy_coney_barrett`: 113/294 matched (38.44%), 100 merits-pair (34.01%)
- `brett_kavanaugh`: 248/430 matched (57.67%), 218 merits-pair (50.70%)
- `clarence_thomas`: 257/439 matched (58.54%), 227 merits-pair (51.71%)
- `elena_kagan`: 256/438 matched (58.45%), 226 merits-pair (51.60%)
- `john_roberts`: 257/439 matched (58.54%), 227 merits-pair (51.71%)
- `ketanji_brown_jackson`: 43/178 matched (24.16%), 42 merits-pair (23.60%)
- `neil_gorsuch`: 256/437 matched (58.58%), 226 merits-pair (51.72%)
- `samuel_alito`: 256/436 matched (58.72%), 226 merits-pair (51.83%)
- `sonia_sotomayor`: 256/438 matched (58.45%), 227 merits-pair (51.83%)

## Side Balance

- Petitioner merits count: 228
- Respondent merits count: 246
- Petitioner-only merits count: 1
- Respondent-only merits count: 19

## Warnings

- `low_term_merits_pair_coverage`: 2021 (21.88%), 2022 (8.62%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: ketanji_brown_jackson (23.60%)

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
