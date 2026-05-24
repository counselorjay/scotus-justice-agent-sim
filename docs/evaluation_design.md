# Evaluation Design: Option B

## Goal

Measure whether improving the dataset improves source-grounded vote prediction quality.

Option B keeps all nine justices in the simulation. Recently appointed justices are included, but
their results are labeled as cold-start when they have limited Supreme Court tenure at the decision
date.

## Leakage Control

Every backtest case has a `decision_date`. Retrieval only uses documents dated before that date.

Example:

```text
Case decided: 2024-06-28
Allowed retrieval: documents dated before 2024-06-28
Blocked retrieval: the decision itself, later revised opinions, later writings
```

This is enforced in `scotus_sim.retrieval.Retriever.search(..., cutoff_date=...)`.

## Cohorts

The harness reports:

- `mature`: justice had at least `cold_start_years` years on the Court as of decision date
- `cold_start`: justice had less than `cold_start_years` years on the Court
- `not_seated`: justice had not yet taken the seat, excluded by default

Default cold-start threshold: `3.0` years.

For a 2023 cutoff, Amy Coney Barrett and Ketanji Brown Jackson will be treated as cold-start
or near-cold-start depending the exact case date and threshold. The threshold can be changed:

```sh
PYTHONPATH=src .venv/bin/python -m scotus_sim.evaluation run \
  --cases evaluation/cases.sample.jsonl \
  --cold-start-years 4 \
  --output output/backtests/predictions_v0.jsonl
```

## Files

- Sample case fixture: `evaluation/cases.sample.jsonl`
- Backtest runner and scorer: `src/scotus_sim/evaluation.py`
- Smoke predictions: `output/backtests/predictions_smoke.jsonl`
- Smoke score: `output/backtests/score_smoke.json`

## Metrics

The first scorer reports:

- overall vote accuracy
- accuracy by justice
- accuracy by cohort (`mature` vs. `cold_start`)
- vote confusion matrix

Next useful metrics:

- case outcome accuracy
- majority coalition overlap
- confidence calibration
- citation quality
- retrieved-source leakage audit

## Important Caveat

The smoke run used `--no-generate`, so all predicted votes are `uncertain`. That run validates the
evaluation plumbing, not predictive performance.

