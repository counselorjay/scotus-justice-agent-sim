# Module Sweep V1 Results

Completed: 2026-05-19

## Purpose

Walk through the remaining candidate accuracy modules and separate them into:

- modules testable from the current case packets,
- modules already partly covered by `case_characterization_features_v1`,
- modules that require new data ingestion before a fair test.

## New Deterministic Module Extractor

Added `scotus-case-modules`, implemented in `src/scotus_sim/case_modules.py`.

It extracts deterministic pre-decision features from the existing case packets:

- lower-court identity and court family,
- first-party and second-party type,
- government side,
- procedural vehicle,
- legal axis,
- precedent availability and precedent-count bucket,
- question-count and issue-tag-count buckets,
- consensus proxy.

Feature output:

- `output/case_features/deterministic_case_modules_v1.jsonl`

Merged deterministic + LLM feature output:

- `output/case_features/combined_case_modules_v1.jsonl`

## Tested Modules

Rows are correct justice-vote predictions out of 108.

### Deterministic Modules Only

| Setting | v6 | v7 | v8 |
| --- | ---: | ---: | ---: |
| full deterministic modules | 47 | 46 | 53 |
| deterministic case global only | 32 | 43 | 67 |
| deterministic justice-case interaction only | 32 | 49 | 52 |
| deterministic case global + justice-case interaction | 34 | 56 | 52 |
| no deterministic case features | 44 | 51 | 60 |

Best deterministic v8 artifact:

- Predictions: `output/backtests/predictions_cases_v8_structured_det_modules_case_global_only.jsonl`
- Score: `output/backtests/score_cases_v8_structured_det_modules_case_global_only.json`
- Comparison versus always-first: `output/backtests/compare_cases_v8_structured_det_modules_case_global_only_vs_always_first.json`
- Audit: `output/leakage_overfit_audit_v8_structured_det_modules_case_global_only.json`
- Result: 67/108, with 29 improvements and 16 regressions versus always-first.

Best deterministic v7 artifact:

- Predictions: `output/backtests/predictions_cases_v7_structured_det_modules_case_both_only.jsonl`
- Score: `output/backtests/score_cases_v7_structured_det_modules_case_both_only.json`
- Comparison versus always-first: `output/backtests/compare_cases_v7_structured_det_modules_case_both_only_vs_always_first.json`
- Audit: `output/leakage_overfit_audit_v7_structured_det_modules_case_both_only.json`
- Result: 56/108, still far below the 78/108 always-first null.

### Combined LLM + Deterministic Modules

| Setting | v6 | v7 | v8 |
| --- | ---: | ---: | ---: |
| combined full | 48 | 51 | 53 |
| combined case global only | 32 | 37 | 58 |
| combined case global + justice-case interaction | 43 | 55 | 51 |

Interpretation: simply merging deterministic and LLM features does not help. It adds noise and split sensitivity.

## Module-by-Module Status

| Module | Current status | Result |
| --- | --- | --- |
| Lower-court direction | Partly covered by LLM `lower_court_direction`; deterministic extractor currently adds lower-court identity, not who won below. | Needs reliable lower-court winner ingestion. |
| Vote coalition | Not implemented as a joint model yet. | Still high-value future work. |
| Case outcome first, votes second | Not implemented yet. | Good next model architecture candidate. |
| Precedent/citation context | Deterministic extractor only captures precedent availability/count because current held-out packets often say precedents not provided. | Needs pre-decision lower-court opinions, briefs, or precedent packets. |
| Party identity | Covered by LLM features and deterministic party-type module. | Useful in isolated splits, not robust yet. |
| Disposition/posture | Covered by LLM procedural/relief posture and deterministic procedural vehicle. | v6-positive historically, v7/v8-negative. |
| Unanimity/lopsidedness | Deterministic `consensus_proxy_det` added as a weak predecision proxy. | Needs a separate case-level classifier. |
| Briefs/merits arguments | Not available in current packets. | Requires brief ingestion. |
| Oral argument | Not available in current packets. | Requires transcript/audio ingestion and post-argument benchmark mode. |
| Null-aware meta-selector | Selector V1 exists, but it is not null-aware yet. | Best next implementation target. |

## Conclusion

The module sweep found more split-specific leads but no robust promotion.

Best clean signal still appears to come from disciplined selection/gating, not from adding more broad features. The next practical improvement should be a null-aware meta-selector that refuses to activate a module unless it beats the selector null across validation splits. In parallel, the biggest data upgrade would be lower-court winner plus brief/precedent ingestion.
