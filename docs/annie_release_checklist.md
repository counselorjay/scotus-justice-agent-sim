# Annie Release Checklist

Use this checklist before Annie posts or shares any pending-case prediction.

## One-Time Setup

- Clone the repo from `https://github.com/counselorjay/scotus-justice-agent-sim`.
- Run the setup commands in `docs/annie_zhao_start_here.md`.
- Confirm the test command passes:

```sh
PYTHONPATH=src .venv/bin/python -m pytest tests/test_build_cross_benchmark_scorecard.py
```

- Create a project X/Twitter account with a neutral handle.
- Pin a methodology post that links the GitHub repo and says the project is simulated, educational, source-grounded, and uncertain.
- Create a simple spreadsheet or table with these columns: case, prediction date, sources, model view, predicted side, confidence, actual result, correct, notes.

## Before Each Prediction

- Create or update the case row in `evaluation/annie/upcoming_trump_cases.jsonl`.
- Use only pre-decision sources.
- Save source links for the docket, briefs, question presented, lower-court opinion, and any neutral case explainer.
- Check the side labels twice. `first_party` and `second_party` must match the merits sides Annie wants to forecast.
- Leave `actual_votes` and `actual_outcome` blank until the decision is released.
- Run the `always_first_party` baseline.
- Run `behavioral_interactions` only as a comparison view.
- Do not use oral-argument overlays unless oral argument has happened and the post clearly labels the overlay as post-argument only.

## Pre-Post Quality Check

Every post should include:

- Case name.
- Forecast date.
- Model view, usually `always_first_party baseline`.
- Predicted side using the real party label. Avoid publishing only `first_party` or `second_party`.
- Short justice-level table or summary if available.
- Source links.
- Simulation warning.
- Confidence label or uncertainty note.

Use this warning text:

```text
Simulated educational forecast. This is a pre-decision research exercise, not legal advice or a claim about actual votes.
```

## After The Decision

- Add actual votes and actual outcome to the case file.
- Score the prediction.
- Post a follow-up with:
  - predicted side,
  - actual side,
  - correct or incorrect,
  - what the model likely missed,
  - any source or labeling issue discovered.
- Update the tracking spreadsheet.
- Keep incorrect predictions. They are useful research evidence.

## When To Ask Jay

Ask Jay before:

- posting a thread that makes a strong accuracy claim,
- describing the project as predictive rather than simulated,
- using optional oral-argument overlays in public,
- changing the side-label convention,
- turning the work into a JEI or research paper outline.

Good first research milestone:

- 5 to 10 timestamped pre-decision predictions.
- A clean results table after decisions.
- A short methodology note.
- A paragraph on the biggest misses and what they reveal.
