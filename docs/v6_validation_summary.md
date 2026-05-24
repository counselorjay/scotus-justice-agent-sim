# V6 Unseen Merits Validation Summary

Generated: 2026-05-19T17:14:50Z

## Purpose

This document freezes the first clean v6 validation readout after the v5 108/108 tuned artifact. It is a validation artifact, not a tuning guide. Do not use these results to tune v6 before declaring a separate experiment.

## Frozen Inputs

- Cases: `evaluation/cases_v6_merits_unseen.jsonl`
- Split manifest: `output/holdout_v6_oyez_sources.json`
- Qwen3.6 predictions: `output/backtests/predictions_cases_v6_merits_unseen_qwen36_m5max_seed7_temp0.jsonl`
- Qwen2.5 72B predictions: `output/backtests/predictions_cases_v6_merits_unseen_qwen25_72b_m5max_seed7_temp0.jsonl`
- Model comparison: `output/backtests/compare_cases_v6_merits_qwen25_72b_vs_qwen36.json`
- Qwen3.6 leakage audit: `output/leakage_overfit_audit_v6_merits_unseen_qwen36.json`
- Qwen2.5 72B leakage audit: `output/leakage_overfit_audit_v6_merits_unseen_qwen25_72b.json`

## Headline Results

| Run | Correct | Total | Accuracy | Unseen guard |
| --- | ---: | ---: | ---: | --- |
| qwen3.6:35b | 57 | 108 | 52.78% | pass |
| qwen2.5:72b-instruct-q4_K_M | 58 | 108 | 53.70% | pass |

The 72B run changed 27 votes relative to qwen3.6. It improved 14 rows and regressed 13 rows, for a net gain of only 1 correct prediction.

## Case-Level Movement

| Case | qwen3.6 | qwen2.5 72B | Delta |
| --- | ---: | ---: | ---: |
| `chevron_usa_inc_v_plaquemines_parish_louisiana_2026` | 3 | 1 | -2 |
| `coney_island_auto_parts_unlimited_inc_v_burton_2026` | 5 | 5 | 0 |
| `first_choice_women_s_resource_centers_inc_v_platkin_2026` | 5 | 3 | -2 |
| `galette_v_new_jersey_transit_corp_2026` | 2 | 1 | -1 |
| `glossip_v_oklahoma_2025` | 5 | 6 | +1 |
| `learning_resources_inc_v_trump_2026` | 5 | 6 | +1 |
| `louisiana_v_callais_2026` | 5 | 4 | -1 |
| `olivier_v_city_of_brandon_mississippi_2026` | 8 | 9 | +1 |
| `rico_v_united_states_2026` | 2 | 1 | -1 |
| `royal_canin_u_s_a_v_wullschleger_2025` | 9 | 9 | 0 |
| `urias_orellana_v_bondi_2026` | 5 | 5 | 0 |
| `wisconsin_bell_inc_cv_united_states_ex_rel_heath_2025` | 3 | 8 | +5 |

## Justice-Level Movement

| Justice | qwen3.6 | qwen2.5 72B | Delta |
| --- | ---: | ---: | ---: |
| Amy Coney Barrett | 5 | 7 | +2 |
| Brett Kavanaugh | 6 | 6 | 0 |
| Clarence Thomas | 6 | 5 | -1 |
| Elena Kagan | 5 | 7 | +2 |
| John Roberts | 4 | 7 | +3 |
| Ketanji Brown Jackson | 8 | 6 | -2 |
| Neil Gorsuch | 6 | 5 | -1 |
| Samuel Alito | 9 | 7 | -2 |
| Sonia Sotomayor | 8 | 8 | 0 |

## Leakage And Overfit Status

Both v6 artifacts now pass the unseen guard:

- tuned/spliced rows: 0
- post-decision source-date flags: 0
- same-case source-title flags: 0
- prior-case overlap: 0
- missing case rows: 0

The earlier Galette warning was manually reviewed and classified as a geography-only false positive. `New York v. New Jersey` shares the token phrase `New Jersey` with `Galette v. New Jersey Transit Corp.`, but it is a different 2023 pre-decision Supreme Court case.

## Interpretation

The v5 108/108 artifact remains valuable as a catalogue of learned interventions, but it should be described as tuned-holdout performance. Fresh v6 unseen accuracy is currently about 53%.

The validation result suggests that model strength alone is not the main bottleneck. The stronger 72B model produced meaningful row churn but almost no net lift. The next credible improvement should be a predeclared module experiment, probably case characterization or side/posture mapping, with the module applied uniformly before scoring and audited afterward.

## Next Predeclared Experiment Boundary

Recommended next run:

- Name: `cases_v6_merits_case_characterization_module_predeclared`
- Policy: run a case characterization module before justice prediction.
- Constraint: the module may use only pre-decision case packet fields, side labels, question text, lower-court posture, and retrieved pre-decision materials.
- Output requirement: store characterization outputs separately from final predictions.
- Evaluation: compare against qwen3.6 and qwen2.5 72B v6 baselines, then audit before inspecting misses.
