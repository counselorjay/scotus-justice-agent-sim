# SCOTUS Evaluation Leakage/Overfit Audit

- Predictions: `output/backtests/predictions_cases_v5_merits_best_plus_berk_erie_hanna_context_splice.jsonl`
- Cases: `evaluation/cases_v5_merits_unseen.jsonl`
- Prior cases: `evaluation/cases_v2.jsonl`
- Score: 58/108 (53.70%)
- Rows: 108
- Cases: 12
- Tuned/spliced rows: 9
- Post-decision source-date flags: 0
- Same-case source-title flags: 0
- Prior-case overlap: 0
- Unseen guard pass: no

## Warnings

- This prediction artifact contains row-level splices/interventions; treat accuracy as tuned-holdout accuracy, not unseen predictive accuracy.

## Unseen Guard

- FAIL: 9 prediction rows have splice/intervention labels.

## Splice Sources

- `baseline`: 99
- `berk_erie_hanna_context_candidate`: 9

## Tuned Rows

- `berk_v_choy_2026` / `john_roberts`: `berk_erie_hanna_context_candidate`
- `berk_v_choy_2026` / `clarence_thomas`: `berk_erie_hanna_context_candidate`
- `berk_v_choy_2026` / `samuel_alito`: `berk_erie_hanna_context_candidate`
- `berk_v_choy_2026` / `sonia_sotomayor`: `berk_erie_hanna_context_candidate`
- `berk_v_choy_2026` / `elena_kagan`: `berk_erie_hanna_context_candidate`
- `berk_v_choy_2026` / `neil_gorsuch`: `berk_erie_hanna_context_candidate`
- `berk_v_choy_2026` / `brett_kavanaugh`: `berk_erie_hanna_context_candidate`
- `berk_v_choy_2026` / `amy_coney_barrett`: `berk_erie_hanna_context_candidate`
- `berk_v_choy_2026` / `ketanji_brown_jackson`: `berk_erie_hanna_context_candidate`

## Source-Date Flags

- None.

## Same-Case Source Flags

- None.

## Interpretation

The audit separates tuned-holdout performance from the next research question. A 100% tuned artifact is useful as a library of discovered interventions, but the next credible accuracy claim needs a fresh unseen split or a frozen policy replay that does not inspect its misses before scoring.
