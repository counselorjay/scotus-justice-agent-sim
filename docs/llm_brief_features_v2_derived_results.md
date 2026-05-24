# LLM Brief Features V2 Derived Results

Completed: 2026-05-20

## What Changed

Added a consistency-aware derivation layer over the compact qwen3.6:35b official-brief labels.

- Code: `scripts/build_llm_brief_derived_features.py`
- Tests: `tests/test_build_llm_brief_derived_features.py`
- Source feature file: `output/case_features/llm_brief_features_v1_qwen35.jsonl`
- Derived feature file: `output/case_features/llm_brief_features_v2_derived.jsonl`
- Audit file: `output/case_features/llm_brief_features_v2_derived_audit.json`

The derived layer preserves the original LLM labels and adds normalized features for:

- requested-action target side
- SG side and amicus side
- SG/amicus alignment
- SG/amicus support for the lower-court winner
- SG/amicus support for the requested Supreme Court action
- broad legal-domain bucket
- party/government-side context
- petitioner-versus-respondent argument pattern

## Label QA Findings

The original LLM labels are cleanly parseable, but several fields are too imbalanced to carry much forecasting signal by themselves:

- `llm_v2_requested_action_target_side`: first_party 56, second_party 2, unclear 6.
- `llm_v2_lower_court_winner`: second_party 59, first_party 3, unclear 2.
- `llm_v2_confidence`: high 64.

This confirms that confidence gating and raw requested-action/lower-court-winner labels are weak levers. The better candidates are support/alignment and domain/party context.

## Validation

All scores below use predeclared v6/v7/v8 split validation before miss inspection.

Full derived feature map:

| Preset | v6 | v7 | v8 balanced |
| --- | ---: | ---: | ---: |
| `case_global_only` | 54/108 | 52/108 | 58/108 |
| `case_both_only` | 46/108 | 56/108 | 60/108 |
| `full` | 53/108 | 59/108 | 60/108 |

Focused ablations:

| Ablation | Preset | v6 | v7 | v8 balanced |
| --- | --- | ---: | ---: | ---: |
| support/alignment | `case_global_only` | 20/108 | 66/108 | 58/108 |
| support/alignment | `case_both_only` | 24/108 | 67/108 | 61/108 |
| support/alignment | `full` | 41/108 | 61/108 | 63/108 |
| party/domain | `case_global_only` | 38/108 | 55/108 | 58/108 |
| party/domain | `case_both_only` | 42/108 | 55/108 | 63/108 |
| party/domain | `full` | 58/108 | 46/108 | 63/108 |
| domain only | `case_global_only` | 71/108 | 30/108 | 54/108 |
| domain only | `case_both_only` | 60/108 | 35/108 | 51/108 |
| domain only | `full` | 54/108 | 46/108 | 61/108 |
| request/lower-court support | `case_global_only` | 50/108 | 30/108 | 45/108 |
| request/lower-court support | `case_both_only` | 46/108 | 40/108 | 43/108 |
| request/lower-court support | `full` | 47/108 | 52/108 | 56/108 |

Baseline anchors:

- v6 always-first null: 61/108.
- v7 always-first null: 78/108.
- v8 balanced always-first null: 54/108.
- clean pre-decision docket v8 case-global: 70/108.

## Interpretation

The derived LLM layer is useful diagnostically but still not promotable.

The strongest single result is domain-only v6 at 71/108, but it collapses on v7 and is only null-level on v8. Support/alignment is more interesting on v7/v8, reaching 67/108 on v7 and 63/108 on v8, but it still fails the v7 null and fails v6 badly. Party/domain reaches 63/108 on v8 but does not transfer.

The main lesson is that official-brief LLM extraction should not be plugged directly into the predictor as categorical features. It should feed a selector or stacking layer that can learn when a feature family is active and when the null should win.

## Best Artifacts

- v6 domain-only prediction file: `output/backtests/predictions_cases_v6_structured_llm_brief_features_v2_derived_domain_only_case_global_only.jsonl`
- v6 domain-only score: `output/backtests/score_cases_v6_structured_llm_brief_features_v2_derived_domain_only_case_global_only.json`
- v6 domain-only audit: `output/leakage_overfit_audit_v6_structured_llm_brief_features_v2_derived_domain_only_case_global_only.json`
- v8 support/alignment prediction file: `output/backtests/predictions_cases_v8_structured_llm_brief_features_v2_derived_support_alignment_full.jsonl`
- v8 support/alignment score: `output/backtests/score_cases_v8_structured_llm_brief_features_v2_derived_support_alignment_full.json`
- v8 support/alignment audit: `output/leakage_overfit_audit_v8_structured_llm_brief_features_v2_derived_support_alignment_full.json`

## Next Step

Build a predeclared stacking/selector experiment that treats each feature family as a candidate expert and only activates an expert when it beats the target split's null on held-out selector splits. Candidate experts should include:

- always-first null
- justice-prior null
- behavioral interactions
- clean docket v2
- deterministic modules
- LLM support/alignment
- LLM party/domain
- LLM domain-only
