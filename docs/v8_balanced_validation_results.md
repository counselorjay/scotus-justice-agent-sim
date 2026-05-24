# V8 Balanced Validation Results

Completed: 2026-05-19

## Purpose

V8 tests the next validation protocol after v7 showed severe first-party skew. The split was built with the new balanced selection mode in `scripts/build_fresh_merits_holdout.py`, excluding all prior evaluation splits.

## Builder Changes

- Added `--selection-mode balanced` to select a holdout with better vote-side and case-outcome balance.
- Added `--candidate-pool` so the builder can inspect more than the first 12 valid Oyez cases.
- Added `--holdout-tag` so new splits are not mislabeled with inherited `unseen-v5` tags.
- Added tests in `tests/test_build_fresh_merits_holdout.py`.

## Split

- Cases: `evaluation/cases_v8_merits_balanced_unseen.jsonl`
- Manifest: `output/holdout_v8_oyez_sources.json`
- Packets: `evaluation/predecision_packets_v8/`
- Split report: `docs/cases_v8_merits_balanced_unseen_split_report.md`
- Split report JSON: `output/split_reports/cases_v8_merits_balanced_unseen_split_report.json`
- Case count: 12
- Vote rows: 108
- Vote-side balance: 54 first-party, 54 second-party
- Outcome balance: 7 first-party outcomes, 5 second-party outcomes
- Unanimity: 7 contested cases, 1 lopsided case, 4 unanimous cases
- Split warnings: none

## Results

| Run | Correct | Total | Accuracy |
| --- | ---: | ---: | ---: |
| Always first party null | 54 | 108 | 50.00% |
| Always second party null | 54 | 108 | 50.00% |
| Justice prior | 55 | 108 | 50.93% |
| Behavioral interactions | 53 | 108 | 49.07% |
| Behavioral + procedural posture | 53 | 108 | 49.07% |

Key artifacts:

- Always-first score: `output/backtests/score_cases_v8_stat_always_first_party.json`
- Always-second score: `output/backtests/score_cases_v8_stat_always_second_party.json`
- Justice-prior score: `output/backtests/score_cases_v8_stat_justice_prior.json`
- Behavioral predictions: `output/backtests/predictions_cases_v8_stat_behavioral_interactions.jsonl`
- Behavioral score: `output/backtests/score_cases_v8_stat_behavioral_interactions.json`
- Procedural-posture predictions: `output/backtests/predictions_cases_v8_stat_casefeat_procedural_posture.jsonl`
- Procedural-posture score: `output/backtests/score_cases_v8_stat_casefeat_procedural_posture.json`
- Procedural-posture audit: `output/leakage_overfit_audit_v8_stat_casefeat_procedural_posture.json`
- Behavioral vs always-first comparison: `output/backtests/compare_cases_v8_behavioral_vs_always_first.json`
- Procedural vs behavioral comparison: `output/backtests/compare_cases_v8_procedural_posture_vs_behavioral.json`

## Interpretation

V8 fixes the validation design problem seen in v7: the vote-side null baselines are exactly 50/50 and the split report has no skew warnings. On this cleaner split, the behavioral interaction model does not beat the null baseline. Procedural posture again fails to generalize, tying behavioral interactions with 1 improvement, 1 regression, and 2 changed votes.

Current status of procedural posture:

- V6: positive, 66/108 versus 63/108 behavioral.
- V7: negative, 43/108 versus 44/108 behavioral, and far below the skewed always-first null.
- V8: neutral-to-negative, 53/108 versus 53/108 behavioral, on a balanced split that neither model beats.

Procedural posture should remain demoted. The next model-side improvement should be a different feature layer or a real trainable learner over structured predecision features, not more procedural-posture tuning.

## Guard Status

The procedural-posture v8 audit passed:

- `unseen_guard_pass`: true
- `tuned_row_count`: 0
- `source_date_leak_count`: 0
- `same_case_source_flag_count`: 0
- `prior_case_overlap_count`: 0
- missing rows: 0

## Next Move

Use v8 as the healthier validation target for the next candidate family:

1. Add calibrated structured features beyond procedural posture: lower-court direction, government side, party type, issue family, and case posture.
2. Replace hand-weighted logit priors with a trainable, regularized model or small tree ensemble over predecision features.
3. Report every candidate against split nulls, behavioral interactions, and v6/v7/v8 generalization, not a single split.
