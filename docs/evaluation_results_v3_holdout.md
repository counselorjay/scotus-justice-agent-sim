# Cases v3 Held-Out Results

Created: 2026-05-16

This is the first held-out measurement after freezing the calibrated `cases_v2` policy. These
results should be read as coalition-alignment accuracy on `majority`/`minority` labels, not merits
prediction by petitioner/respondent or government/challenger side.

## Artifacts

- Held-out cases: `evaluation/cases_v3_holdout.jsonl`
- Source manifest: `output/holdout_v3_oyez_sources.json`
- Frozen policy manifest: `evaluation/policies/frozen_cases_v2_policy_manifest.json`
- Raw qwen35 predictions:
  `output/backtests/predictions_cases_v3_holdout_baseline_qwen35_m5pro_seed7_temp0.jsonl`
- Coalition-calibrated qwen35 predictions:
  `output/backtests/predictions_cases_v3_holdout_coalition_calibrated_qwen35_m5pro_seed7_temp0.jsonl`

## Comparison Summary

| Run | Correct | Total | Accuracy | Interpretation |
| --- | ---: | ---: | ---: | --- |
| Majority prior | 101 | 144 | 70.14% | Non-LLM baseline: always predict majority. |
| Raw qwen35 M5 Pro | 74 | 144 | 51.39% | Overpredicted minority dissents. |
| Coalition-calibrated qwen35 M5 Pro | 101 | 144 | 70.14% | Repaired the minority overprediction but did not beat the prior. |

## Measured Improvement

Raw qwen35 versus majority prior:

- Delta: -18.75 percentage points.
- Improved rows versus prior: 15.
- Regressed rows versus prior: 42.
- Changed vote rows: 57.

Coalition-calibrated qwen35 versus raw qwen35:

- Delta: +18.75 percentage points.
- Improved rows: 38.
- Regressed rows: 11.
- Changed vote rows: 49.

Coalition-calibrated qwen35 versus majority prior:

- Delta: 0.00 percentage points.
- Improved rows: 7.
- Regressed rows: 7.
- Changed vote rows: 14.

## Main Error Pattern

The raw qwen35 prompt chose `minority` too often:

- Majority actual, predicted majority: 59.
- Majority actual, predicted minority: 42.
- Minority actual, predicted majority: 28.
- Minority actual, predicted minority: 15.

The coalition-calibrated prompt corrected most of that overprediction:

- Majority actual, predicted majority: 94.
- Majority actual, predicted minority: 7.
- Minority actual, predicted majority: 36.
- Minority actual, predicted minority: 7.

The calibration therefore increased base-rate discipline, but it also missed more true dissent rows.

## Weak Spots

Lowest by-case scores in the calibrated run:

- `national_pork_producers_council_v_ross_2023`: 4/9.
- `williams_v_reed_2025`: 4/9.
- `bittner_v_united_states_2023`: 5/9.
- `cruz_v_arizona_2023`: 5/9.

Lowest by-justice scores:

- Clarence Thomas: 8/16.
- Samuel Alito: 9/16.
- Ketanji Brown Jackson: 9/16.

## Interpretation

This held-out pass does not yet show that the justice-agent system beats a simple coalition prior.
It does show that the raw forced-choice prompt had a measurable minority-overprediction problem and
that a generic coalition-calibration instruction fixes that problem without using case-specific
held-out corrections.

The next improvement should not be row-level tuning. The better next move is to upgrade the
held-out labels from `majority`/`minority` to pre-decision merits-side labels and add pre-decision
context packets for the weakest cases, then validate on a new holdout slice.

