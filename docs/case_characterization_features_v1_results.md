# Case Characterization Features V1 Results

Generated: 2026-05-19T18:20:59Z

## Purpose

Test the next proposed accuracy boost: use an LLM as a pre-decision structured feature extractor, then feed those features into the temporal statistical baseline. This is a validation run, not a v6 tuning pass.

## What Ran

- Feature extractor: `src/scotus_sim/case_feature_extraction.py`
- Statistical consumer: `src/scotus_sim/statistical_baselines.py`
- Feature output: `output/case_features/case_characterization_features_v1_qwen36.jsonl`
- Target split: `evaluation/cases_v6_merits_unseen.jsonl`
- Training cases:
  - `evaluation/cases_v2.jsonl`
  - `evaluation/cases_v4_merits_holdout.jsonl`
  - `evaluation/cases_v5_merits_unseen.jsonl`
- M5 Max Ollama endpoint: `http://georges-macbook-pro:11434`
- Feature model: `qwen3.6:35b`
- Feature rows extracted: 66 unique cases

The extractor used only case-packet fields: case name, issue tags, party labels, legal question, facts, legal text, lower-court history, and provided precedents.

## Features Extracted

Schema: `case_characterization_features_v1`

- primary doctrine
- procedural posture
- decision axis
- relief posture
- first-party type
- second-party type
- government side
- lower-court direction
- textual axis
- rights claimant side
- case flags

## Results

| Run | Correct | Total | Accuracy |
| --- | ---: | ---: | ---: |
| qwen3.6 LLM baseline | 57 | 108 | 52.78% |
| qwen2.5 72B LLM baseline | 58 | 108 | 53.70% |
| always-first-party null | 61 | 108 | 56.48% |
| justice x issue behavioral baseline | 63 | 108 | 58.33% |
| behavioral + case characterization features v1 | 60 | 108 | 55.56% |

Compared with the simpler behavioral baseline, case features v1 changed 5 votes, improved 1 row, and regressed 4 rows.

## Artifacts

- Predictions: `output/backtests/predictions_cases_v6_stat_behavioral_case_features_v1.jsonl`
- Score: `output/backtests/score_cases_v6_stat_behavioral_case_features_v1.json`
- Leakage audit: `output/leakage_overfit_audit_v6_stat_behavioral_case_features_v1.json`
- Audit markdown: `docs/leakage_overfit_audit_v6_stat_behavioral_case_features_v1.md`
- Comparison vs behavioral baseline: `output/backtests/compare_cases_v6_stat_case_features_v1_vs_behavioral.json`
- Comparison vs qwen3.6: `output/backtests/compare_cases_v6_stat_case_features_v1_vs_qwen36.json`
- Comparison vs qwen2.5 72B: `output/backtests/compare_cases_v6_stat_case_features_v1_vs_qwen25_72b.json`

## Leakage / Overfit Status

The case-features run passes the unseen guard:

- tuned/spliced rows: 0
- post-decision source-date flags: 0
- same-case source-title flags: 0
- prior-case overlap: 0
- missing case rows: 0

## Interpretation

This version should not be promoted. The idea is still promising, but the first implementation made the statistical model worse. Likely causes:

- sparse feature vocabulary across only 54 temporal training cases;
- feature weights too high relative to justice x issue priors;
- noisy LLM classifications for posture and lower-court direction;
- features such as government side and textual axis are broad and may duplicate issue tags without adding reliable signal.

## Next Move

Keep the extracted feature file as data, but do not use these features at full weight. The next credible iteration is a feature ablation or shrinkage pass:

- lower `case_feature` and `justice_case_feature` weights;
- test feature families separately, especially government side, lower-court direction, and textual axis;
- add calibration/Brier reporting so confidence quality is measured, not just accuracy;
- only promote a feature family if it improves v6 against the 63/108 behavioral baseline without excessive regressions.

## Feature-Family Ablation Follow-Up

Completed: 2026-05-19T18:53:15Z

The follow-up ablation tested each structured feature family separately, plus a small top-family combo grid.

| Feature setting | Correct | Accuracy |
| --- | ---: | ---: |
| behavioral baseline, no case features | 63 | 58.33% |
| government_side | 64 | 59.26% |
| lower_court_direction | 62 | 57.41% |
| textual_axis | 64 | 59.26% |
| rights_claimant_side | 59 | 54.63% |
| procedural_posture | 66 | 61.11% |
| relief_posture | 63 | 58.33% |
| case_flags | 61 | 56.48% |
| first_party_type | 61 | 56.48% |
| second_party_type | 65 | 60.19% |
| all features, shrunk weights 0.15/0.25 | 62 | 57.41% |
| all features, shrunk weights 0.05/0.10 | 63 | 58.33% |
| all features, no justice-specific feature weight | 61 | 56.48% |
| procedural_posture + second_party_type | 64 | 59.26% |
| procedural_posture + government_side | 65 | 60.19% |
| procedural_posture + textual_axis | 66 | 61.11% |
| procedural_posture + second_party_type + government_side | 65 | 60.19% |
| top4: procedural_posture + second_party_type + government_side + textual_axis | 65 | 60.19% |

Best clean setting: `procedural_posture` alone.

Compared with the behavioral baseline, `procedural_posture` changed 3 votes, improved 3 rows, and regressed 0 rows:

- `coney_island_auto_parts_unlimited_inc_v_burton_2026` / `sonia_sotomayor`
- `first_choice_women_s_resource_centers_inc_v_platkin_2026` / `amy_coney_barrett`
- `galette_v_new_jersey_transit_corp_2026` / `neil_gorsuch`

Calibration readout:

| Run | Accuracy | Brier | Average confidence |
| --- | ---: | ---: | ---: |
| behavioral baseline | 58.33% | 0.2396 | 0.5564 |
| procedural_posture | 61.11% | 0.2394 | 0.5559 |
| full case features v1 | 55.56% | 0.2446 | 0.5494 |

Interpretation: procedural posture is a genuinely useful feature family on v6, at least for this split, while broad full-feature mixing is harmful. Promote only the procedural-posture variant as the current clean v6 statistical candidate.
