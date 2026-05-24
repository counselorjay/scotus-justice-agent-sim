# Oral Drift Audit V1, Rolling V3

## Fold Diagnostics

- `rolling_year_2020`: raw +0, availability +0, questions +0, raw changed 0.0%, question/raw overlap 1.00
- `rolling_year_2021`: raw +1, availability +3, questions +3, raw changed 5.7%, question/raw overlap 0.93
- `rolling_year_2022`: raw +14, availability +19, questions +14, raw changed 11.9%, question/raw overlap 1.00
- `rolling_year_2023`: raw -8, availability -2, questions -8, raw changed 3.0%, question/raw overlap 1.00
- `rolling_year_2024`: raw +4, availability +3, questions +4, raw changed 4.0%, question/raw overlap 1.00
- `rolling_year_2025`: raw -3, availability -3, questions -3, raw changed 2.5%, question/raw overlap 1.00

- Negative raw oral folds: rolling_year_2023, rolling_year_2025
- Positive raw oral folds: rolling_year_2021, rolling_year_2022, rolling_year_2024

## Negative-Versus-Positive Drift

### issue_tags

- Distance: 0.347
- `scdb_issue_area=8`: negative 15.26%, positive 10.13%, delta +5.13%
- `scdb_issue_area=9`: negative 7.62%, positive 4.68%, delta +2.93%
- `scdb_issue_area=1`: negative 8.51%, positive 11.09%, delta -2.58%
- `scdb_issue=80070`: negative 2.13%, positive 0.00%, delta +2.13%
- `scdb_issue=10450`: negative 2.13%, positive 0.00%, delta +2.13%
- `scdb_issue=90330`: negative 1.66%, positive 0.00%, delta +1.66%
- `scdb_issue=70010`: negative 0.00%, positive 1.64%, delta -1.64%
- `scdb_issue_area=3`: negative 2.55%, positive 4.17%, delta -1.61%

### justice

- Distance: 0.074
- `ketanji_brown_jackson`: negative 11.06%, positive 3.66%, delta +7.40%
- `neil_gorsuch`: negative 10.96%, positive 12.12%, delta -1.16%
- `clarence_thomas`: negative 11.15%, positive 12.12%, delta -0.97%
- `john_roberts`: negative 11.15%, positive 12.12%, delta -0.97%
- `elena_kagan`: negative 11.15%, positive 12.12%, delta -0.97%
- `sonia_sotomayor`: negative 11.15%, positive 12.12%, delta -0.97%
- `brett_kavanaugh`: negative 11.15%, positive 12.12%, delta -0.97%
- `samuel_alito`: negative 11.06%, positive 11.99%, delta -0.93%

### oral_features

- Distance: 0.133
- `oral_argument_ketanji_brown_jackson_question_bucket=none`: negative 0.03%, positive 2.59%, delta -2.55%
- `oral_argument_ketanji_brown_jackson_turn_bucket=none`: negative 0.03%, positive 2.59%, delta -2.55%
- `oral_argument_ketanji_brown_jackson_turn_bucket=high`: negative 3.54%, positive 1.20%, delta +2.34%
- `oral_argument_ketanji_brown_jackson_question_bucket=high`: negative 2.99%, positive 1.07%, delta +1.93%
- `oral_argument_liberal_question_count_bucket=high`: negative 2.01%, positive 0.85%, delta +1.16%
- `oral_argument_liberal_question_count_bucket=medium`: negative 1.84%, positive 2.77%, delta -0.94%
- `oral_argument_sonia_sotomayor_turn_bucket=high`: negative 3.40%, positive 2.68%, delta +0.72%
- `oral_argument_sonia_sotomayor_turn_bucket=medium`: negative 0.44%, positive 1.12%, delta -0.68%
