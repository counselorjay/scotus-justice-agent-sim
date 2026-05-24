# LLM Brief Features V1 Results

Completed: 2026-05-20

## What changed

Added compact LLM extraction over official pre-decision SCOTUS brief text.

- Code: `scripts/build_llm_brief_features.py`
- Tests: `tests/test_build_llm_brief_features.py`
- Feature file: `output/case_features/llm_brief_features_v1_qwen35.jsonl`
- Raw response log: `output/case_features/llm_brief_features_v1_qwen35_raw.jsonl`

The extractor asks the model for a small controlled JSON schema:

- lower-court winner
- requested Supreme Court action
- primary legal domain
- decision axis
- petitioner and respondent argument themes
- amicus support direction
- SG participation
- confidence and short source-grounded evidence notes

M5 Max run:

- Model: `qwen3.6:35b`
- Cases: 64/64
- Status: 64 `ok`, 0 errors
- Input source: official `supremecourt.gov` pre-decision brief/docket text

`gpt-oss:120b` was probed first, but returned an empty Ollama response in JSON mode. `llama3.3:70b-instruct-q4_K_M` was probed next, but was too slow for the extraction packet shape. `qwen3.6:35b` was the stable extraction model for this pass.

## Validation

Raw compact LLM feature map:

| Preset | v6 | v7 | v8 balanced |
| --- | ---: | ---: | ---: |
| `case_global_only` | 48/108 | 53/108 | 46/108 |
| `case_both_only` | 53/108 | 43/108 | 54/108 |
| `full` | 53/108 | 42/108 | 59/108 |
| always-first null | 61/108 | 78/108 | 54/108 |

Focused ablations:

| Ablation | v6 | v7 | v8 balanced |
| --- | ---: | ---: | ---: |
| lower-court winner + requested action | 50/108 | 30/108 | 54/108 |
| lower-court winner only | 50/108 | 30/108 | 54/108 |
| requested action only | 50/108 | 30/108 | 54/108 |
| legal domain + decision axis | 65/108 | 30/108 | 39/108 |

Side-normalized derived map:

| Preset | v6 | v7 | v8 balanced |
| --- | ---: | ---: | ---: |
| `side_normalized_case_global_only` | 59/108 | 30/108 | 42/108 |
| `side_normalized_case_both_only` | 62/108 | 36/108 | 44/108 |
| `side_normalized_full` | 56/108 | 44/108 | 60/108 |

Best artifacts:

- v6 domain+axis prediction file: `output/backtests/predictions_cases_v6_structured_llm_brief_features_v1_qwen35_domain_axis_case_global_only.jsonl`
- v6 domain+axis score: `output/backtests/score_cases_v6_structured_llm_brief_features_v1_qwen35_domain_axis_case_global_only.json`
- v6 domain+axis comparison: `output/backtests/compare_cases_v6_structured_llm_brief_features_v1_qwen35_domain_axis_case_global_only_vs_always_first.json`
- v6 domain+axis audit: `output/leakage_overfit_audit_v6_structured_llm_brief_features_v1_qwen35_domain_axis_case_global_only.json`
- v8 full prediction file: `output/backtests/predictions_cases_v8_structured_llm_brief_features_v1_qwen35_full.jsonl`
- v8 full score: `output/backtests/score_cases_v8_structured_llm_brief_features_v1_qwen35_full.json`
- v8 full comparison: `output/backtests/compare_cases_v8_structured_llm_brief_features_v1_qwen35_full_vs_always_first.json`
- v8 full audit: `output/leakage_overfit_audit_v8_structured_llm_brief_features_v1_qwen35_full.json`

## Interpretation

The compact LLM feature layer is clean and auditable, but it is not promotable as a simple structured feature map. It found a v6-only legal-domain/axis signal at 65/108, but that collapses on v7 and v8. The v8 full map beats the balanced always-first null modestly, 59/108 versus 54/108, but remains below the clean pre-decision docket structural feature result of 70/108.

The side-normalized derivation also failed to transfer. It slightly beats the v6 null in one preset, 62/108 versus 61/108, but collapses on v7 and v8. This suggests the main remaining issue is not just label orientation; the LLM labels themselves need QA or richer modeling before they should influence forecasts.

The next improvement should not add more broad labels. It should use these LLM extractions as a quality-control layer:

- verify whether lower-court winner and requested-action labels are accurate case-by-case
- add selector-gated use of domain/axis only when validation splits beat the null
- consider second-pass extraction only for uncertain or contradictory cases
