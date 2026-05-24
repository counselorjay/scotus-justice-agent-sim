# SCOTUS Evaluation Leakage/Overfit Audit

- Predictions: `output/backtests/predictions_cases_v6_structured_llm_brief_features_v1_qwen35_domain_axis_case_global_only.jsonl`
- Cases: `evaluation/cases_v6_merits_unseen.jsonl`
- Prior cases: `evaluation/cases_v5_merits_unseen.jsonl`
- Score: 65/108 (60.19%)
- Rows: 108
- Cases: 12
- Tuned/spliced rows: 0
- Post-decision source-date flags: 0
- Same-case source-title flags: 0
- Prior-case overlap: 0
- Unseen guard pass: yes

## Warnings

- No audit warnings.

## Unseen Guard

- PASS: no splice labels, leakage flags, prior overlap, or missing case rows.

## Splice Sources

- `unlabeled`: 108

## Tuned Rows

- None.

## Source-Date Flags

- None.

## Same-Case Source Flags

- None.

## Interpretation

The audit separates tuned-holdout performance from the next research question. A 100% tuned artifact is useful as a library of discovered interventions, but the next credible accuracy claim needs a fresh unseen split or a frozen policy replay that does not inspect its misses before scoring.
