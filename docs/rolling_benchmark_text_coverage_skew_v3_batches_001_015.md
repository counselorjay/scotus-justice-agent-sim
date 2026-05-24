# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 207 (47.15%)
- Cases with both merits sides: 185 (42.14%)
- Cases with any merits side: 200 (45.56%)
- Cases with amicus text: 196 (44.65%)
- Total predecision text chars: 309148520

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 33/64 matched (51.56%), 26 merits-pair (40.62%)
- `2021`: 0/64 matched (0.00%), 0 merits-pair (0.00%)
- `2022`: 5/58 matched (8.62%), 5 merits-pair (8.62%)
- `2023`: 25/59 matched (42.37%), 24 merits-pair (40.68%)
- `2024`: 13/63 matched (20.63%), 13 merits-pair (20.63%)

## By Issue Area

- `1`: 39/86 matched (45.35%), 32 merits-pair (37.21%)
- `10`: 10/15 matched (66.67%), 9 merits-pair (60.00%)
- `11`: 2/6 matched (33.33%), 0 merits-pair (0.00%)
- `12`: 6/9 matched (66.67%), 6 merits-pair (66.67%)
- `13`: 3/6 matched (50.00%), 3 merits-pair (50.00%)
- `14`: 3/4 matched (75.00%), 2 merits-pair (50.00%)
- `2`: 31/75 matched (41.33%), 27 merits-pair (36.00%)
- `3`: 15/31 matched (48.39%), 14 merits-pair (45.16%)
- `4`: 7/17 matched (41.18%), 7 merits-pair (41.18%)
- `5`: 4/8 matched (50.00%), 2 merits-pair (25.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 4/14 matched (28.57%), 4 merits-pair (28.57%)
- `8`: 56/111 matched (50.45%), 55 merits-pair (49.55%)
- `9`: 24/51 matched (47.06%), 21 merits-pair (41.18%)
- `unknown`: 1/3 matched (33.33%), 1 merits-pair (33.33%)

## By Justice

- `amy_coney_barrett`: 64/294 matched (21.77%), 59 merits-pair (20.07%)
- `brett_kavanaugh`: 198/430 matched (46.05%), 176 merits-pair (40.93%)
- `clarence_thomas`: 207/439 matched (47.15%), 185 merits-pair (42.14%)
- `elena_kagan`: 206/438 matched (47.03%), 184 merits-pair (42.01%)
- `john_roberts`: 207/439 matched (47.15%), 185 merits-pair (42.14%)
- `ketanji_brown_jackson`: 43/178 matched (24.16%), 42 merits-pair (23.60%)
- `neil_gorsuch`: 206/437 matched (47.14%), 184 merits-pair (42.11%)
- `samuel_alito`: 206/436 matched (47.25%), 184 merits-pair (42.20%)
- `sonia_sotomayor`: 206/438 matched (47.03%), 185 merits-pair (42.24%)

## Side Balance

- Petitioner merits count: 186
- Respondent merits count: 199
- Petitioner-only merits count: 1
- Respondent-only merits count: 14

## Warnings

- `low_term_merits_pair_coverage`: 2021 (0.00%), 2022 (8.62%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: amy_coney_barrett (20.07%), ketanji_brown_jackson (23.60%)

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
