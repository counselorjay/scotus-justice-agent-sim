# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 237 (53.99%)
- Cases with both merits sides: 213 (48.52%)
- Cases with any merits side: 230 (52.39%)
- Cases with amicus text: 226 (51.48%)
- Total predecision text chars: 371461851

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 63/64 matched (98.44%), 54 merits-pair (84.38%)
- `2021`: 0/64 matched (0.00%), 0 merits-pair (0.00%)
- `2022`: 5/58 matched (8.62%), 5 merits-pair (8.62%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 46/86 matched (53.49%), 39 merits-pair (45.35%)
- `10`: 10/15 matched (66.67%), 9 merits-pair (60.00%)
- `11`: 2/6 matched (33.33%), 0 merits-pair (0.00%)
- `12`: 6/9 matched (66.67%), 6 merits-pair (66.67%)
- `13`: 4/6 matched (66.67%), 3 merits-pair (50.00%)
- `14`: 3/4 matched (75.00%), 2 merits-pair (50.00%)
- `2`: 38/75 matched (50.67%), 34 merits-pair (45.33%)
- `3`: 17/31 matched (54.84%), 16 merits-pair (51.61%)
- `4`: 11/17 matched (64.71%), 10 merits-pair (58.82%)
- `5`: 4/8 matched (50.00%), 2 merits-pair (25.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 4/14 matched (28.57%), 4 merits-pair (28.57%)
- `8`: 61/111 matched (54.95%), 60 merits-pair (54.05%)
- `9`: 28/51 matched (54.90%), 25 merits-pair (49.02%)
- `unknown`: 1/3 matched (33.33%), 1 merits-pair (33.33%)

## By Justice

- `amy_coney_barrett`: 94/294 matched (31.97%), 87 merits-pair (29.59%)
- `brett_kavanaugh`: 228/430 matched (53.02%), 204 merits-pair (47.44%)
- `clarence_thomas`: 237/439 matched (53.99%), 213 merits-pair (48.52%)
- `elena_kagan`: 236/438 matched (53.88%), 212 merits-pair (48.40%)
- `john_roberts`: 237/439 matched (53.99%), 213 merits-pair (48.52%)
- `ketanji_brown_jackson`: 43/178 matched (24.16%), 42 merits-pair (23.60%)
- `neil_gorsuch`: 236/437 matched (54.00%), 212 merits-pair (48.51%)
- `samuel_alito`: 236/436 matched (54.13%), 212 merits-pair (48.62%)
- `sonia_sotomayor`: 236/438 matched (53.88%), 213 merits-pair (48.63%)

## Side Balance

- Petitioner merits count: 214
- Respondent merits count: 229
- Petitioner-only merits count: 1
- Respondent-only merits count: 16

## Warnings

- `low_term_merits_pair_coverage`: 2021 (0.00%), 2022 (8.62%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: ketanji_brown_jackson (23.60%)

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
