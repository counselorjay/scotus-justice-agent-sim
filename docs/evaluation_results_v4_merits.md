# Cases v4 Merits-Side Results

Created: 2026-05-16

This is the first held-out merits-side benchmark after the coalition-label v3 run. The case file maps each justice's historical vote to `first_party` or `second_party` using Oyez `winning_party` metadata, then evaluates whether the justice-agent predicts the legal side rather than simply majority/minority alignment.

## Artifacts

- Held-out cases: `evaluation/cases_v4_merits_holdout.jsonl`
- Pre-decision packets: `evaluation/predecision_packets/`
- Merits builder: `scripts/build_merits_holdout.py`
- Structured priors: `src/scotus_sim/priors.py`
- Two-stage prompt path: `src/scotus_sim/agent.py`

## Baselines And Runs

| Run | Correct | Total | Accuracy | Notes |
| --- | ---: | ---: | ---: | --- |
| First-party prior | 67 | 144 | 46.53% | Always predicts first party. |
| Second-party prior | 77 | 144 | 53.47% | Always predicts second party. |
| Ideological/government prior | 79 | 144 | 54.86% | Deterministic heuristic baseline. |
| qwen35 M5 Max raw merits | 88 | 144 | 61.11% | Beats heuristic prior by 9 rows. |
| qwen35 M5 Max two-stage priors | 90 | 144 | 62.50% | Beats raw qwen35 by 2 rows and heuristic prior by 11 rows. |

## Measured Improvement

Raw qwen35 versus ideological/government prior:

- Delta: +6.25 percentage points.
- Improved rows: 32.
- Regressed rows: 23.
- Changed rows: 55.

Two-stage priors versus raw qwen35:

- Delta: +1.39 percentage points.
- Improved rows: 10.
- Regressed rows: 8.
- Changed rows: 18.

Two-stage priors versus ideological/government prior:

- Delta: +7.64 percentage points.
- Improved rows: 37.
- Regressed rows: 26.
- Changed rows: 63.

## Weak Spots

Lowest by-case scores for the current best run:

- `stanley_v_city_of_sanford_florida_2025`: 3/9.
- `bittner_v_united_states_2023`: 4/9.
- `bouarfa_v_mayorkas_2024`: 4/9.
- `cruz_v_arizona_2023`: 4/9.
- `national_pork_producers_council_v_ross_2023`: 4/9.
- `rudisill_v_mcdonough_2024`: 4/9.
- `williams_v_reed_2025`: 4/9.

Lowest by-justice scores:

- Elena Kagan: 7/16.
- Sonia Sotomayor: 7/16.
- Brett Kavanaugh: 8/16.
- Neil Gorsuch: 9/16.

## Interpretation

This is the first benchmark where the justice-agent system beats deterministic baselines on a more meaningful held-out target. The improvement is still modest. The structured-prior two-stage prompt helped, but only by two rows over raw qwen35, which means the next iteration should focus on either a stronger M5 Max model comparison or generic issue-family guidance for procedural posture, benefits/statutory entitlement, and civil penalties cases.
