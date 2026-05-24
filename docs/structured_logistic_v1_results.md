# Structured Logistic V1 Results

Completed: 2026-05-19

## Purpose

This run tested whether a small trainable structured-feature model can beat the hand-weighted statistical baselines after v8 exposed that the prior handcrafted model is not robust enough.

The model is intentionally local, simple, and auditable:

- Code: `src/scotus_sim/structured_model.py`
- CLI: `scotus-structured-model`
- Tests: `tests/test_structured_model.py`
- Feature source: `output/case_features/case_characterization_features_v1_qwen36.jsonl`
- Training rule: for each target case, train only on cases with decision dates before the target case.
- Target splits: v6, v7, v8.

## Results

| Split | Null To Beat | Behavioral | Procedural | Structured Logistic V1 |
| --- | ---: | ---: | ---: | ---: |
| v6 | 61/108 always-first | 63/108 | 66/108 | 64/108 |
| v7 | 78/108 always-first | 44/108 | 43/108 | 50/108 |
| v8 | 54/108 always-first or always-second | 53/108 | 53/108 | 57/108 |

## Artifacts

- v6 predictions: `output/backtests/predictions_cases_v6_structured_logistic_v1.jsonl`
- v6 score: `output/backtests/score_cases_v6_structured_logistic_v1.json`
- v6 audit: `output/leakage_overfit_audit_v6_structured_logistic_v1.json`
- v7 predictions: `output/backtests/predictions_cases_v7_structured_logistic_v1.jsonl`
- v7 score: `output/backtests/score_cases_v7_structured_logistic_v1.json`
- v7 audit: `output/leakage_overfit_audit_v7_structured_logistic_v1.json`
- v8 predictions: `output/backtests/predictions_cases_v8_structured_logistic_v1.jsonl`
- v8 score: `output/backtests/score_cases_v8_structured_logistic_v1.json`
- v8 audit: `output/leakage_overfit_audit_v8_structured_logistic_v1.json`

Comparisons:

- v6 vs behavioral: `output/backtests/compare_cases_v6_structured_logistic_vs_behavioral.json`
- v6 vs procedural: `output/backtests/compare_cases_v6_structured_logistic_vs_procedural.json`
- v7 vs always-first: `output/backtests/compare_cases_v7_structured_logistic_vs_always_first.json`
- v7 vs behavioral: `output/backtests/compare_cases_v7_structured_logistic_vs_behavioral.json`
- v8 vs always-first: `output/backtests/compare_cases_v8_structured_logistic_vs_always_first.json`
- v8 vs behavioral: `output/backtests/compare_cases_v8_structured_logistic_vs_behavioral.json`

## Interpretation

Structured Logistic V1 is useful but not promotable as the new best model.

What improved:

- On v8, it beats both the balanced null and behavioral interactions: 57/108 versus 54/108 null and 53/108 behavioral.
- On v7, it beats behavioral interactions: 50/108 versus 44/108.
- On v6, it beats behavioral interactions by one row: 64/108 versus 63/108.

What failed:

- It does not beat the v6 procedural-posture candidate, which remains 66/108 on v6.
- It badly misses the v7 split-specific null, where always-first is 78/108.
- It has high vote churn: v6 changes 49 votes versus behavioral, v7 changes 30 versus behavioral, and v8 changes 40 versus behavioral.

Current status:

- Procedural posture remains demoted because it is v6-positive but v7/v8-negative.
- Structured Logistic V1 is a better direction than hand-weighted priors, but it needs calibration and probably stronger, less sparse features before promotion.

## Next Move

The next iteration should reduce churn and improve calibration:

1. Add a null-aware gate: use the structured model only when its confidence clears a calibrated threshold over the split null or justice prior.
2. Add feature ablations for the trainable model, especially issue-only, justice-issue, case-features-only, and no-case-features.
3. Consider a small tree/extra-trees style model if dependencies allow it, or a pure-Python averaged perceptron as a second learner.

## Gate And Ablation Follow-Up

Completed: 2026-05-19

Added deterministic null-aware gating to `scotus-structured-model gate`. The gate starts from a fallback prediction file and uses the structured model only when:

- the structured prediction differs from the fallback, and
- structured confidence is at or above the configured threshold.

Also ran a no-case-features ablation to test whether the LLM-derived case characterization features were helping.

### Null-Gate Results

Using always-first as the split null fallback:

| Split | Structured Full | Best Full Null-Gate | No-Case-Features | Best No-Case Null-Gate |
| --- | ---: | ---: | ---: | ---: |
| v6 | 64/108 | 64/108 at 0.60-0.70 | 45/108 | 56/108 at 0.70 |
| v7 | 50/108 | 51/108 at 0.70 | 53/108 | 51/108 at 0.55 |
| v8 | 57/108 | 56/108 at 0.65-0.70 | 61/108 | 62/108 at 0.60 or 0.70 |

Best new artifact:

- Predictions: `output/backtests/predictions_cases_v8_structured_logistic_v1_no_case_features_null_gate_060.jsonl`
- Score: `output/backtests/score_cases_v8_structured_logistic_v1_no_case_features_null_gate_060.json`
- Comparison versus null: `output/backtests/compare_cases_v8_structured_logistic_v1_no_case_features_null_gate_060_vs_null.json`
- Audit: `output/leakage_overfit_audit_v8_structured_logistic_v1_no_case_features_null_gate_060.json`
- Result: 62/108, 57.41%, with 22 improvements and 14 regressions versus the 54/108 always-first null.

### Interpretation

This is a useful lead but still not a global promotion.

- Removing LLM case features helps v7 and v8 but badly hurts v6, which means the current case-feature layer is split-sensitive.
- The no-case-features null-gated model gives the best v8 result so far on the balanced split, but it does not transfer to v6 or v7.
- The next credible move is feature-family control inside the trainable learner, not a broader full-feature model. The target should be stable gains across v6/v8 while explicitly acknowledging that v7 is a skew-stress split.
