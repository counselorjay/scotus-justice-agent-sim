# Structured Feature-Family Ablation Results

Completed: 2026-05-19

## Change

Added explicit feature-family controls to `scotus-structured-model run`:

- `justice`
- `issue`
- `justice_issue`
- `lower_court`
- `justice_lower_court`
- `case_feature`
- `justice_case_feature`

The structured model now also filters non-legal administrative issue tags before training or prediction:

- `holdout`
- `oyez-derived`
- tags beginning with `unseen-`

This keeps split labels out of the issue-feature channel while preserving the existing `--no-case-features` compatibility flag.

## Results

Rows are correct justice-vote predictions out of 108.

| Feature family | v6 | v7 | v8 | Mean |
| --- | ---: | ---: | ---: | ---: |
| full sanitized | 64 | 47 | 56 | 55.67 |
| no case features | 44 | 51 | 60 | 51.67 |
| justice only | 55 | 48 | 53 | 52.00 |
| issue only | 44 | 26 | 72 | 47.33 |
| justice + issue + justice_issue | 51 | 51 | 66 | 56.00 |
| lower only | 41 | 40 | 58 | 46.33 |
| justice + lower | 45 | 53 | 56 | 51.33 |
| case global only | 71 | 19 | 61 | 50.33 |
| justice-case interaction only | 63 | 56 | 58 | 59.00 |
| case global + justice-case interaction | 73 | 48 | 59 | 60.00 |

## Best Artifacts

Strongest v8 artifact:

- Predictions: `output/backtests/predictions_cases_v8_structured_logistic_v1_1_issue_only_sanitized.jsonl`
- Score: `output/backtests/score_cases_v8_structured_logistic_v1_1_issue_only_sanitized.json`
- Comparison versus always-first: `output/backtests/compare_cases_v8_structured_v1_1_issue_only_sanitized_vs_always_first.json`
- Audit: `output/leakage_overfit_audit_v8_structured_logistic_v1_1_issue_only_sanitized.json`
- Result: 72/108, 66.67%, with 18 improvements and 0 regressions versus the balanced always-first null.

Strongest v6 artifact:

- Predictions: `output/backtests/predictions_cases_v6_structured_logistic_v1_1_case_both_only_sanitized.jsonl`
- Score: `output/backtests/score_cases_v6_structured_logistic_v1_1_case_both_only_sanitized.json`
- Comparison versus always-first: `output/backtests/compare_cases_v6_structured_v1_1_case_both_only_sanitized_vs_always_first.json`
- Audit: `output/leakage_overfit_audit_v6_structured_logistic_v1_1_case_both_only_sanitized.json`
- Result: 73/108, 67.59%, with 34 improvements and 22 regressions versus always-first.

## Interpretation

Feature-family controls are a meaningful improvement to the evaluation process, but not yet a globally promotable model.

- v8 has a striking issue-only lead, but the same feature family fails badly on v6 and v7. Treat it as a split-specific clue, not a new production policy.
- v6 strongly likes case-characterization features, especially global plus justice-case interactions. v7 does not.
- The most stable family across splits is justice-case interaction only: 63/108 on v6, 56/108 on v7, and 58/108 on v8.
- The next credible model should use feature families as gated modules selected by predeclared validation rules, not by inspecting the target split after scoring.

## Next Move

Build a predeclared feature-family selector:

1. For each target split, score candidate families only on temporally earlier validation splits.
2. Select the family or ensemble rule before evaluating the target split.
3. Evaluate once on the target split and audit it as an unseen replay.

That gives us a real path toward higher accuracy without quietly tuning to the holdout.
