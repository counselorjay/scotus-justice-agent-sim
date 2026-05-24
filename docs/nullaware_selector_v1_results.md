# Null-Aware Selector V1 Results

Completed: 2026-05-20

## Change

Extended `scotus-structured-model select` with a null-aware guard.

The selector can now receive:

- selector-validation null prediction files,
- a target null fallback prediction file,
- a minimum margin over the selector null,
- an option requiring the selected module to beat the null on every selector split.

If no candidate clears the guard, the selector emits the target null predictions and records `__null__` in the manifest.

## Rule Tested

Rule: select a feature-family module only if it beats the always-first null by at least 1 vote on every selector split.

Selector design: leave-one-split diagnostic.

| Target | Selector splits | Selected | Score | Null score |
| --- | --- | --- | ---: | ---: |
| v6 | v7 + v8 | `__null__` | 61/108 | 61/108 |
| v7 | v6 + v8 | `__null__` | 78/108 | 78/108 |
| v8 | v6 + v7 | `__null__` | 54/108 | 54/108 |

## Why The Guard Blocked Candidates

The strongest candidate for each target did not clear the per-split null requirement:

| Target | Best candidate on selector evidence | Aggregate margin | Worst split margin |
| --- | --- | ---: | ---: |
| v6 | `case_interaction_only` | -20 | -24 |
| v7 | `case_both_only` | +9 | -3 |
| v8 | `full` | -16 | -19 |

The v7 case is the important one: aggregate selector evidence made `case_both_only` look useful, but it still lost to the null on one selector split. The stricter guard prevented that module from replacing the much stronger v7 null.

## Artifacts

- v6 predictions: `output/backtests/predictions_cases_v6_structured_nullaware_selector_v1_eachsplit.jsonl`
- v6 score: `output/backtests/score_cases_v6_structured_nullaware_selector_v1_eachsplit.json`
- v6 manifest: `output/backtests/manifest_cases_v6_structured_nullaware_selector_v1_eachsplit.json`
- v6 comparison: `output/backtests/compare_cases_v6_structured_nullaware_selector_v1_eachsplit_vs_always_first.json`
- v6 audit: `output/leakage_overfit_audit_v6_structured_nullaware_selector_v1_eachsplit.json`
- v7 predictions: `output/backtests/predictions_cases_v7_structured_nullaware_selector_v1_eachsplit.jsonl`
- v7 score: `output/backtests/score_cases_v7_structured_nullaware_selector_v1_eachsplit.json`
- v7 manifest: `output/backtests/manifest_cases_v7_structured_nullaware_selector_v1_eachsplit.json`
- v7 comparison: `output/backtests/compare_cases_v7_structured_nullaware_selector_v1_eachsplit_vs_always_first.json`
- v7 audit: `output/leakage_overfit_audit_v7_structured_nullaware_selector_v1_eachsplit.json`
- v8 predictions: `output/backtests/predictions_cases_v8_structured_nullaware_selector_v1_eachsplit.jsonl`
- v8 score: `output/backtests/score_cases_v8_structured_nullaware_selector_v1_eachsplit.json`
- v8 manifest: `output/backtests/manifest_cases_v8_structured_nullaware_selector_v1_eachsplit.json`
- v8 comparison: `output/backtests/compare_cases_v8_structured_nullaware_selector_v1_eachsplit_vs_always_first.json`
- v8 audit: `output/leakage_overfit_audit_v8_structured_nullaware_selector_v1_eachsplit.json`

## Conclusion

This is a process win, not a new accuracy ceiling.

The null-aware guard protects the benchmark from split-specific modules. It correctly blocks the fragile v8 and v6 leads and preserves the v7 null, which remains the best model on that skew-stress split.

The next meaningful accuracy work should move to data that is not already in the current packets:

1. lower-court winner and disposition,
2. merits brief argument structure,
3. pre-decision precedent/citation network,
4. oral-argument signals in a separate post-argument benchmark mode.
