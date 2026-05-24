# Rolling Benchmark Text Coverage Skew Audit

Leakage-safe coverage skew audit for official predecision docket text.
This audit uses docket matching, predecision date filtering, SCDB descriptive fields, and known Court composition. It does not use vote labels or outcome labels.

## Overall

- Cases: 439
- Matched cases: 227 (51.71%)
- Cases with both merits sides: 204 (46.47%)
- Cases with any merits side: 220 (50.11%)
- Cases with amicus text: 216 (49.20%)
- Total predecision text chars: 348915249

## By Term

- `2018`: 73/73 matched (100.00%), 66 merits-pair (90.41%)
- `2019`: 58/58 matched (100.00%), 51 merits-pair (87.93%)
- `2020`: 53/64 matched (82.81%), 45 merits-pair (70.31%)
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
- `2`: 35/75 matched (46.67%), 31 merits-pair (41.33%)
- `3`: 16/31 matched (51.61%), 15 merits-pair (48.39%)
- `4`: 8/17 matched (47.06%), 8 merits-pair (47.06%)
- `5`: 4/8 matched (50.00%), 2 merits-pair (25.00%)
- `6`: 2/3 matched (66.67%), 2 merits-pair (66.67%)
- `7`: 4/14 matched (28.57%), 4 merits-pair (28.57%)
- `8`: 59/111 matched (53.15%), 58 merits-pair (52.25%)
- `9`: 27/51 matched (52.94%), 24 merits-pair (47.06%)
- `unknown`: 1/3 matched (33.33%), 1 merits-pair (33.33%)

## By Justice

- `amy_coney_barrett`: 84/294 matched (28.57%), 78 merits-pair (26.53%)
- `brett_kavanaugh`: 218/430 matched (50.70%), 195 merits-pair (45.35%)
- `clarence_thomas`: 227/439 matched (51.71%), 204 merits-pair (46.47%)
- `elena_kagan`: 226/438 matched (51.60%), 203 merits-pair (46.35%)
- `john_roberts`: 227/439 matched (51.71%), 204 merits-pair (46.47%)
- `ketanji_brown_jackson`: 43/178 matched (24.16%), 42 merits-pair (23.60%)
- `neil_gorsuch`: 226/437 matched (51.72%), 203 merits-pair (46.45%)
- `samuel_alito`: 226/436 matched (51.83%), 203 merits-pair (46.56%)
- `sonia_sotomayor`: 226/438 matched (51.60%), 204 merits-pair (46.58%)

## Side Balance

- Petitioner merits count: 205
- Respondent merits count: 219
- Petitioner-only merits count: 1
- Respondent-only merits count: 15

## Warnings

- `low_term_merits_pair_coverage`: 2021 (0.00%), 2022 (8.62%), 2024 (20.63%)
- `low_issue_area_merits_pair_coverage`: none
- `low_justice_merits_pair_coverage`: ketanji_brown_jackson (23.60%)

## Interpretation

- Use this before text-derived feature experiments to see whether coverage is broad enough for fair validation.
- A text-feature model should be gated or stratified if coverage is concentrated in a few terms, issue areas, or justice cohorts.
