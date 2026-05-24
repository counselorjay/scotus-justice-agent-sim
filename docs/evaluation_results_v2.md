# Evaluation Results v2

Date: 2026-05-14

## Run

- Benchmark: `evaluation/cases_v2.jsonl`
- Predictions: `output/backtests/predictions_cases_v2_qwen35.jsonl`
- Score: `output/backtests/score_cases_v2_qwen35.json`
- Dataset: `full-court-v0`
- Model: `qwen3.6:35b-a3b-nvfp4`
- Retrieval: per-justice vector index, temporal cutoff at decision date, issue-aware reranking

## Result

- Overall: 177/234, 75.6%
- Mature justices: 152/200, 76.0%
- Cold-start justices: 25/34, 73.5%

## By Justice

| Justice | Correct | Total | Accuracy |
|---|---:|---:|---:|
| Amy Coney Barrett | 23 | 26 | 88.5% |
| Samuel Alito | 21 | 26 | 80.8% |
| Neil Gorsuch | 21 | 26 | 80.8% |
| Brett Kavanaugh | 21 | 26 | 80.8% |
| John Roberts | 20 | 26 | 76.9% |
| Clarence Thomas | 19 | 26 | 73.1% |
| Elena Kagan | 19 | 26 | 73.1% |
| Ketanji Brown Jackson | 18 | 26 | 69.2% |
| Sonia Sotomayor | 15 | 26 | 57.7% |

## Weakest Cases

| Case | Correct | Total | Accuracy |
|---|---:|---:|---:|
| Fischer v. United States | 2 | 9 | 22.2% |
| CFPB v. Community Financial Services Association | 4 | 9 | 44.4% |
| Mallory v. Norfolk Southern | 4 | 9 | 44.4% |
| Harrington v. Purdue Pharma | 5 | 9 | 55.6% |
| Murthy v. Missouri | 5 | 9 | 55.6% |

## Interpretation

The larger benchmark reduced measured accuracy from the 5-case v1 score of 80.0% to 75.6%.
That is a healthier baseline because it includes more cross-cutting coalitions, unanimous cases,
and procedure-heavy cases. The main failure mode is not raw retrieval plumbing; it is coalition
calibration in cases where the actual vote does not map cleanly onto broad ideological priors.

## Next Iteration

Run the same benchmark with `llama3.3:70b-instruct-q4_K_M` on the M5 Max before changing prompts,
retrieval, or profiles. That isolates model capability from system-design changes.
