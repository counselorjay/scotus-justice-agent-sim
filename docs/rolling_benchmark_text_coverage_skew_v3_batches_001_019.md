# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 247 (56.26%)
- Cases with both merits sides: 217 (49.43%)
- Cases with any merits side: 237 (53.99%)
- Cases with amicus text: 236 (53.76%)
- Total predecision text chars: 383600174

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 64/64 matched (100.00%), 54 merits-pair (84.38%)
- `2021`: 9/64 matched (14.06%), 4 merits-pair (6.25%)
- `2022`: 5/58 matched (8.62%), 5 merits-pair (8.62%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 48/86 matched (55.81%), 40 merits-pair (46.51%)
- `10`: 11/15 matched (73.33%), 10 merits-pair (66.67%)
- `11`: 3/6 matched (50.00%), 0 merits-pair (0.00%)
- `12`: 6/9 matched (66.67%), 6 merits-pair (66.67%)
- `13`: 4/6 matched (66.67%), 3 merits-pair (50.00%)
- `14`: 3/4 matched (75.00%), 2 merits-pair (50.00%)
- `2`: 40/75 matched (53.33%), 34 merits-pair (45.33%)
- `3`: 17/31 matched (54.84%), 16 merits-pair (51.61%)
- `4`: 11/17 matched (64.71%), 10 merits-pair (58.82%)
- `5`: 4/8 matched (50.00%), 2 merits-pair (25.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 4/14 matched (28.57%), 4 merits-pair (28.57%)
- `8`: 63/111 matched (56.76%), 60 merits-pair (54.05%)
- `9`: 30/51 matched (58.82%), 27 merits-pair (52.94%)
- `unknown`: 1/3 matched (33.33%), 1 merits-pair (33.33%)

## By Justice

- `amy_coney_barrett`: 104/294 matched (35.37%), 91 merits-pair (30.95%)
- `brett_kavanaugh`: 238/430 matched (55.35%), 208 merits-pair (48.37%)
- `clarence_thomas`: 247/439 matched (56.26%), 217 merits-pair (49.43%)
- `elena_kagan`: 246/438 matched (56.16%), 216 merits-pair (49.32%)
- `john_roberts`: 247/439 matched (56.26%), 217 merits-pair (49.43%)
- `ketanji_brown_jackson`: 43/178 matched (24.16%), 42 merits-pair (23.60%)
- `neil_gorsuch`: 246/437 matched (56.29%), 216 merits-pair (49.43%)
- `samuel_alito`: 246/436 matched (56.42%), 216 merits-pair (49.54%)
- `sonia_sotomayor`: 246/438 matched (56.16%), 217 merits-pair (49.54%)

## Side Balance

- Petitioner merits count: 218
- Respondent merits count: 236
- Petitioner-only merits count: 1
- Respondent-only merits count: 19

## Warnings

- `low_term_merits_pair_coverage`: 2021 (6.25%), 2022 (8.62%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: ketanji_brown_jackson (23.60%)

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
