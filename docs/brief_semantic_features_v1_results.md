# Brief Semantic Features V1 Results

Completed: 2026-05-20

## What changed

Added a rule-based semantic feature extractor over the official pre-decision SCOTUS brief text corpus.

- Code: `scripts/build_brief_semantic_features.py`
- Feature file: `output/case_features/brief_semantic_features_v1.jsonl`
- Merged structural + semantic feature file: `output/case_features/official_docket_plus_brief_semantic_features_v1.jsonl`

The extractor uses only docket text rows dated before each case decision date. It scans cert petitions, merits briefs, reply briefs, amicus briefs, and case documents for coarse legal-domain, interpretive-method, procedural-posture, requested-action, SG, and United States participation signals.

## Validation

| Feature map / preset | v6 | v7 | v8 balanced |
| --- | ---: | ---: | ---: |
| `brief_semantic_features_v1_case_global_only` | 44/108 | 30/108 | 51/108 |
| `brief_semantic_features_v1_case_both_only` | 57/108 | 48/108 | 60/108 |
| `brief_semantic_features_v1_full` | 54/108 | 45/108 | 61/108 |
| `official_docket_plus_brief_semantic_case_global_only` | 35/108 | 30/108 | 52/108 |
| `official_docket_plus_brief_semantic_case_both_only` | 52/108 | 50/108 | 63/108 |
| `official_docket_plus_brief_semantic_full` | 48/108 | 49/108 | 60/108 |
| always-first null | 61/108 | 78/108 | 54/108 |

Best semantic-only artifact:

- v8 prediction file: `output/backtests/predictions_cases_v8_structured_brief_semantic_features_v1_full.jsonl`
- v8 score: `output/backtests/score_cases_v8_structured_brief_semantic_features_v1_full.json`
- v8 comparison against null: `output/backtests/compare_cases_v8_structured_brief_semantic_features_v1_full_vs_always_first.json`
- v8 audit: `output/leakage_overfit_audit_v8_structured_brief_semantic_features_v1_full.json`

Best merged artifact:

- v8 prediction file: `output/backtests/predictions_cases_v8_structured_official_docket_plus_brief_semantic_features_v1_case_both_only.jsonl`
- v8 score: `output/backtests/score_cases_v8_structured_official_docket_plus_brief_semantic_features_v1_case_both_only.json`
- v8 comparison against null: `output/backtests/compare_cases_v8_structured_official_docket_plus_brief_semantic_features_v1_case_both_only_vs_always_first.json`
- v8 audit: `output/leakage_overfit_audit_v8_structured_official_docket_plus_brief_semantic_features_v1_case_both_only.json`

## Interpretation

This was a useful negative result. The first semantic pass adds some v8-balanced signal, but it is weaker than clean docket metadata alone and does not fix v6/v7 transfer. The merged structural + semantic map underperformed the clean structural docket map, which means the current semantic feature set is too noisy for the small split sizes.

The next meaningful improvement should make the semantic layer more discriminating rather than broader:

- extract side-specific argument summaries with an LLM into a small controlled JSON schema
- separately identify lower-court winner and requested Supreme Court action
- split amicus support direction where docket/event text reliably says support of petitioner or respondent
- add a null-aware selector so semantic features only activate when they beat split-specific nulls in selector validation
