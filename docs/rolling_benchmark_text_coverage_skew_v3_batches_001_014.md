# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 197 (44.87%)
- Cases with both merits sides: 177 (40.32%)
- Cases with any merits side: 191 (43.51%)
- Cases with amicus text: 186 (42.37%)
- Total predecision text chars: 292909457

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 23/64 matched (35.94%), 18 merits-pair (28.12%)
- `2021`: 0/64 matched (0.00%), 0 merits-pair (0.00%)
- `2022`: 5/58 matched (8.62%), 5 merits-pair (8.62%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 36/86 matched (41.86%), 30 merits-pair (34.88%)
- `10`: 10/15 matched (66.67%), 9 merits-pair (60.00%)
- `11`: 1/6 matched (16.67%), 0 merits-pair (0.00%)
- `12`: 5/9 matched (55.56%), 5 merits-pair (55.56%)
- `13`: 3/6 matched (50.00%), 3 merits-pair (50.00%)
- `14`: 3/4 matched (75.00%), 2 merits-pair (50.00%)
- `2`: 30/75 matched (40.00%), 26 merits-pair (34.67%)
- `3`: 15/31 matched (48.39%), 14 merits-pair (45.16%)
- `4`: 7/17 matched (41.18%), 7 merits-pair (41.18%)
- `5`: 4/8 matched (50.00%), 2 merits-pair (25.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 4/14 matched (28.57%), 4 merits-pair (28.57%)
- `8`: 54/111 matched (48.65%), 53 merits-pair (47.75%)
- `9`: 22/51 matched (43.14%), 19 merits-pair (37.25%)
- `unknown`: 1/3 matched (33.33%), 1 merits-pair (33.33%)

## By Justice

- `amy_coney_barrett`: 55/294 matched (18.71%), 52 merits-pair (17.69%)
- `brett_kavanaugh`: 188/430 matched (43.72%), 168 merits-pair (39.07%)
- `clarence_thomas`: 197/439 matched (44.87%), 177 merits-pair (40.32%)
- `elena_kagan`: 196/438 matched (44.75%), 176 merits-pair (40.18%)
- `john_roberts`: 197/439 matched (44.87%), 177 merits-pair (40.32%)
- `ketanji_brown_jackson`: 43/178 matched (24.16%), 42 merits-pair (23.60%)
- `neil_gorsuch`: 196/437 matched (44.85%), 176 merits-pair (40.27%)
- `samuel_alito`: 197/436 matched (45.18%), 177 merits-pair (40.60%)
- `sonia_sotomayor`: 196/438 matched (44.75%), 177 merits-pair (40.41%)

## Side Balance

- Petitioner merits count: 178
- Respondent merits count: 190
- Petitioner-only merits count: 1
- Respondent-only merits count: 13

## Warnings

- `low_term_merits_pair_coverage`: 2021 (0.00%), 2022 (8.62%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: amy_coney_barrett (17.69%), ketanji_brown_jackson (23.60%)

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
