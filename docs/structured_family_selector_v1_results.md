# Structured Family Selector V1 Results

Completed: 2026-05-19

## Change

Added `scotus-structured-model select`, a predeclared feature-family selector.

The selector:

- scores candidate feature-family presets on declared selector-validation splits,
- excludes the selector-validation split from its own probe training pool,
- still applies the per-case temporal cutoff inside each probe,
- chooses the highest validation score before target scoring,
- writes a selector manifest so the choice is auditable.

This is meant to prevent target-miss inspection from choosing the feature module.

## Candidate Presets

- `full`
- `no_case_features`
- `justice_only`
- `issue_only`
- `justice_issue_only`
- `lower_only`
- `justice_lower_only`
- `case_global_only`
- `case_interaction_only`
- `case_both_only`

## Replay 1: V8-Selected Transfer

Selector evidence: `evaluation/cases_v8_merits_balanced_unseen.jsonl`.

| Target | Selected preset | Score | Always-first null | Delta |
| --- | --- | ---: | ---: | ---: |
| v6 | `issue_only` | 44/108 | 61/108 | -17 |
| v7 | `justice_issue_only` | 51/108 | 78/108 | -27 |

Interpretation: the v8 issue/issue-interaction signal does not transfer. This is a clean negative result and argues against promoting the v8 issue-only artifact despite its 72/108 local score.

## Replay 2: Leave-One-Split Selector Diagnostic

Selector evidence: the two non-target splits. This is not a pure chronological forecast because the splits are not strictly ordered. It is a stability diagnostic.

| Target | Selector evidence | Selected preset | Score | Always-first null | Delta |
| --- | --- | --- | ---: | ---: | ---: |
| v6 | v7 + v8 | `case_interaction_only` | 63/108 | 61/108 | +2 |
| v7 | v6 + v8 | `case_both_only` | 48/108 | 78/108 | -30 |
| v8 | v6 + v7 | `full` | 56/108 | 54/108 | +2 |

Interpretation: stability selection modestly beats null on v6 and v8 but still fails badly on v7. V7 remains a skew-stress split where always-first dominates.

## Artifacts

V8-selected transfer:

- v6 predictions: `output/backtests/predictions_cases_v6_structured_family_selector_v1_v8_selected.jsonl`
- v6 score: `output/backtests/score_cases_v6_structured_family_selector_v1_v8_selected.json`
- v6 manifest: `output/backtests/manifest_cases_v6_structured_family_selector_v1_v8_selected.json`
- v6 comparison: `output/backtests/compare_cases_v6_structured_family_selector_v1_v8_selected_vs_always_first.json`
- v6 audit: `output/leakage_overfit_audit_v6_structured_family_selector_v1_v8_selected.json`
- v7 predictions: `output/backtests/predictions_cases_v7_structured_family_selector_v1_v8_selected.jsonl`
- v7 score: `output/backtests/score_cases_v7_structured_family_selector_v1_v8_selected.json`
- v7 manifest: `output/backtests/manifest_cases_v7_structured_family_selector_v1_v8_selected.json`
- v7 comparison: `output/backtests/compare_cases_v7_structured_family_selector_v1_v8_selected_vs_always_first.json`
- v7 audit: `output/leakage_overfit_audit_v7_structured_family_selector_v1_v8_selected.json`

Leave-one-split diagnostic:

- v6 predictions: `output/backtests/predictions_cases_v6_structured_family_selector_v1_leave_one_split.jsonl`
- v6 score: `output/backtests/score_cases_v6_structured_family_selector_v1_leave_one_split.json`
- v6 manifest: `output/backtests/manifest_cases_v6_structured_family_selector_v1_leave_one_split.json`
- v6 comparison: `output/backtests/compare_cases_v6_structured_family_selector_v1_leave_one_split_vs_always_first.json`
- v6 audit: `output/leakage_overfit_audit_v6_structured_family_selector_v1_leave_one_split.json`
- v7 predictions: `output/backtests/predictions_cases_v7_structured_family_selector_v1_leave_one_split.jsonl`
- v7 score: `output/backtests/score_cases_v7_structured_family_selector_v1_leave_one_split.json`
- v7 manifest: `output/backtests/manifest_cases_v7_structured_family_selector_v1_leave_one_split.json`
- v7 comparison: `output/backtests/compare_cases_v7_structured_family_selector_v1_leave_one_split_vs_always_first.json`
- v7 audit: `output/leakage_overfit_audit_v7_structured_family_selector_v1_leave_one_split.json`
- v8 predictions: `output/backtests/predictions_cases_v8_structured_family_selector_v1_leave_one_split.jsonl`
- v8 score: `output/backtests/score_cases_v8_structured_family_selector_v1_leave_one_split.json`
- v8 manifest: `output/backtests/manifest_cases_v8_structured_family_selector_v1_leave_one_split.json`
- v8 comparison: `output/backtests/compare_cases_v8_structured_family_selector_v1_leave_one_split_vs_always_first.json`
- v8 audit: `output/leakage_overfit_audit_v8_structured_family_selector_v1_leave_one_split.json`

## Conclusion

Feature-family selection helps the research discipline, but V1 is not an accuracy breakthrough.

The main lesson is that split-specific modules are fragile. The next useful improvement is either:

1. build a new balanced v9 split with stricter chronology and use v8 only as selector evidence, or
2. add a null-aware selector rule that refuses to select a module unless it beats the selector null across multiple validation splits.
