# Oral Drift Audit V1, Rolling V4

## Fold Diagnostics

- `rolling_year_2012`: raw +0, availability +0, questions +0, raw changed 0.0%, question/raw overlap 1.00
- `rolling_year_2013`: raw +10, availability +6, questions +13, raw changed 12.5%, question/raw overlap 0.67
- `rolling_year_2014`: raw +15, availability +16, questions +15, raw changed 14.1%, question/raw overlap 1.00
- `rolling_year_2015`: raw -2, availability -2, questions -2, raw changed 6.1%, question/raw overlap 1.00
- `rolling_year_2016`: raw -13, availability -12, questions -13, raw changed 3.9%, question/raw overlap 1.00
- `rolling_year_2017`: raw +12, availability +12, questions +12, raw changed 6.2%, question/raw overlap 1.00
- `rolling_year_2018`: raw +5, availability +5, questions +5, raw changed 3.1%, question/raw overlap 1.00

- Negative raw oral folds: rolling_year_2015, rolling_year_2016
- Positive raw oral folds: rolling_year_2013, rolling_year_2014, rolling_year_2017, rolling_year_2018

## Negative-Versus-Positive Drift

### issue_tags

- Distance: 0.282
- `scdb_issue_area=8`: negative 13.35%, positive 9.64%, delta +3.71%
- `scdb_issue_area=9`: negative 4.73%, positive 8.07%, delta -3.34%
- `scdb_issue_area=1`: negative 15.40%, positive 13.03%, delta +2.37%
- `scdb_issue=80060`: negative 2.60%, positive 0.63%, delta +1.96%
- `scdb_issue=10440`: negative 1.33%, positive 0.00%, delta +1.33%
- `scdb_issue_area=4`: negative 1.37%, positive 2.47%, delta -1.10%
- `scdb_issue=10130`: negative 1.35%, positive 0.35%, delta +1.00%
- `scdb_issue=10450`: negative 1.33%, positive 0.35%, delta +0.98%

### justice

- Distance: 0.055
- `neil_gorsuch`: negative 0.00%, positive 5.55%, delta -5.55%
- `elena_kagan`: negative 19.97%, positive 18.52%, delta +1.46%
- `john_roberts`: negative 20.10%, positive 19.03%, delta +1.08%
- `sonia_sotomayor`: negative 19.97%, positive 18.90%, delta +1.07%
- `clarence_thomas`: negative 20.10%, positive 19.04%, delta +1.07%
- `samuel_alito`: negative 19.84%, positive 18.97%, delta +0.87%

### oral_features

- Distance: 0.047
- `oral_argument_neil_gorsuch_turn_bucket=none`: negative 3.85%, positive 2.83%, delta +1.02%
- `oral_argument_neil_gorsuch_question_bucket=none`: negative 3.85%, positive 2.83%, delta +1.02%
- `oral_argument_neil_gorsuch_question_bucket=medium`: negative 0.00%, positive 0.66%, delta -0.66%
- `oral_argument_neil_gorsuch_turn_bucket=high`: negative 0.00%, positive 0.55%, delta -0.55%
- `oral_argument_neil_gorsuch_turn_bucket=medium`: negative 0.00%, positive 0.45%, delta -0.45%
- `oral_argument_sonia_sotomayor_question_bucket=high`: negative 1.15%, positive 1.59%, delta -0.44%
- `oral_argument_samuel_alito_turn_bucket=high`: negative 0.98%, positive 1.36%, delta -0.38%
- `oral_argument_sonia_sotomayor_question_bucket=medium`: negative 2.34%, positive 2.03%, delta +0.31%
