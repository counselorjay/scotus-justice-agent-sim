# Evaluation Results v1

Generated: 2026-05-14

## What Changed

Held model constant at `qwen3.6:35b-a3b-nvfp4` on the M5 Max and improved:

- case packets with richer facts, precedents, and side labels
- issue-aware retrieval reranking
- forced-choice prompts with explicit vote meanings
- multi-case benchmark coverage

## Loper Bright Single-Case Progress

| Run | Model | Retrieval/Prompt | Correct | Accuracy |
|---|---|---|---:|---:|
| v0 | `gemma4:e4b` | forced choice | 4/9 | 44.4% |
| v0 | `qwen3.6:35b-a3b-nvfp4` | forced choice | 6/9 | 66.7% |
| v2 | `qwen3.6:35b-a3b-nvfp4` | issue rerank + side labels | 7/9 | 77.8% |

## 5-Case Benchmark

Cases:

- `loper_bright_2024`
- `biden_v_nebraska_2023`
- `garland_v_cargill_2024`
- `ohio_v_epa_2024`
- `students_fair_admissions_unc_2023`

Overall:

- Correct: 36/45
- Accuracy: 80.0%
- Mature cohort: 32/38, 84.2%
- Cold-start cohort: 4/7, 57.1%

## By Case

| Case | Correct | Accuracy |
|---|---:|---:|
| Loper Bright | 7/9 | 77.8% |
| Biden v. Nebraska | 6/9 | 66.7% |
| Garland v. Cargill | 6/9 | 66.7% |
| Ohio v. EPA | 8/9 | 88.9% |
| SFFA v. UNC | 9/9 | 100.0% |

## By Justice

| Justice | Correct | Accuracy |
|---|---:|---:|
| John Roberts | 5/5 | 100% |
| Clarence Thomas | 5/5 | 100% |
| Samuel Alito | 5/5 | 100% |
| Neil Gorsuch | 5/5 | 100% |
| Brett Kavanaugh | 5/5 | 100% |
| Amy Coney Barrett | 4/5 | 80% |
| Elena Kagan | 3/5 | 60% |
| Sonia Sotomayor | 2/5 | 40% |
| Ketanji Brown Jackson | 2/5 | 40% |

## Interpretation

The strongest pattern is that the system is now good at predicting the conservative majority in
high-salience ideological or administrative-power cases. It still overpredicts the conservative side
for Sotomayor, Kagan, and Jackson in some administrative/statutory cases.

That suggests the next quality improvements should focus on:

- more liberal-justice administrative-law materials
- better detection of stare decisis and institutionalist reasoning
- retrieval that separately asks for counter-position evidence
- cold-start support for Jackson from D.D.C., D.C. Circuit, sentencing, administrative, and statutory
  interpretation records

## Output Files

- `output/backtests/predictions_cases_v1_qwen35.jsonl`
- `output/backtests/score_cases_v1_qwen35.json`
- `output/backtests/predictions_loper_v2_sides_qwen35.jsonl`
- `output/backtests/score_loper_v2_sides_qwen35.json`

