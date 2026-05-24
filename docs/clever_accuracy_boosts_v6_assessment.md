# Clever Accuracy Boosts, V6 Assessment

Generated: 2026-05-19

## What We Deployed

Added a temporal statistical baseline module:

- Code: `src/scotus_sim/statistical_baselines.py`
- Tests: `tests/test_statistical_baselines.py`
- CLI entrypoint: `scotus-stat-baseline`

The module predicts each justice separately and uses only cases decided before the target case date. It supports:

- null baselines: always first party, always second party, global prior, justice prior;
- justice x issue interaction priors;
- lower-court and justice x lower-court priors;
- probability/confidence output;
- a simple confidence-gated LLM/statistical ensemble.

This is not a random forest yet. It is the lowest-risk local equivalent of the same idea: structured nonlinear justice and issue interactions, measured against null baselines before introducing new dependencies.

## Measurement Setup

- Target split: `evaluation/cases_v6_merits_unseen.jsonl`
- Training files: `evaluation/cases_v2.jsonl`, `evaluation/cases_v4_merits_holdout.jsonl`, `evaluation/cases_v5_merits_unseen.jsonl`
- Temporal rule: for each target case, train only on cases with `decision_date` earlier than the target case.
- No post-decision opinion text.
- No row-level v6 miss tuning.

## Results

| Run | Correct | Total | Accuracy |
| --- | ---: | ---: | ---: |
| qwen3.6 LLM baseline | 57 | 108 | 52.78% |
| qwen2.5 72B LLM baseline | 58 | 108 | 53.70% |
| Always first party | 61 | 108 | 56.48% |
| Always second party | 47 | 108 | 43.52% |
| Justice prior | 61 | 108 | 56.48% |
| Justice x issue behavioral interactions | 63 | 108 | 58.33% |

The first important finding is humbling but useful: the simple always-first-party null beats both LLM baselines on this v6 split. That means the project should stop evaluating raw LLM accuracy without null baselines.

The second finding is constructive: justice x issue interactions beat both nulls and both LLM baselines, reaching 63/108.

## Ensemble Diagnostics

Confidence-gated qwen3.6 plus statistical interaction model:

| Statistical confidence threshold | Correct | Accuracy | Interpretation |
| ---: | ---: | ---: | --- |
| 0.50 | 63 | 58.33% | equivalent to taking the statistical model whenever available |
| 0.55 | 63 | 58.33% | same score with fewer swaps |
| 0.60 | 59 | 54.63% | small lift over qwen3.6 |
| 0.65 | 57 | 52.78% | no changes |
| 0.68 | 57 | 52.78% | no changes |

These threshold measurements are exploratory diagnostics, not a promoted tuned threshold. The current statistical confidence scale is conservative; most useful decisions sit below 0.65.

## Technique-by-Technique Assessment

| Technique | Current status | V6 result |
| --- | --- | --- |
| Predict each justice separately | Already present in LLM evaluator and new statistical module | Required foundation |
| Use only pre-decision data | Present in temporal retrieval and rolling statistical training | V6 artifacts pass leakage guard |
| Feature-engineer justice x issue interactions | Newly deployed | Best clean score: 63/108 |
| Random forests / extremely randomized trees | Not yet deployed | Candidate next step after feature matrix stabilizes |
| Temporal rolling training | Newly deployed in statistical module | Prevents using same-day/future cases |
| Baseline beating | Newly measured explicitly | LLM loses to always-first-party null; statistical model beats it |
| Crowd + model ensembles | Not deployed | Could be simulated later with external human forecasts or multiple model families |
| Oral argument signals | Not deployed | Requires transcript ingestion and argument-date split |
| Network/citation features | Not deployed | Good next data expansion after case characterization |
| Separate legal merits from behavioral priors | Partially deployed | Statistical behavioral prior now separate from LLM merits reader |
| Confidence calibration | Partially deployed | Statistical probabilities exist; calibration needs more held-out data |
| LLM as feature extractor | Not yet deployed | Recommended next module |

## Interpretation

The biggest immediate lesson is not “use a bigger LLM.” The qwen2.5 72B run gained only one row over qwen3.6, while the statistical justice x issue prior gained six rows over qwen3.6 and five rows over qwen2.5 72B.

The strongest next architecture is likely:

1. LLM extracts structured case characterization from pre-decision packets.
2. Statistical model consumes those features plus justice x issue, lower-court, party/posture, and historical vote priors.
3. LLM generates reasoning after the vote model, not as the sole vote predictor.

## Next Recommended Experiment

Deploy `case_characterization_features_v1`:

- Use the M5 Max LLM only as a feature extractor.
- Extract structured fields: doctrine, procedural posture, relief posture, government/private side, lower-court direction, textual/statutory/constitutional axis, rights claimant, federalism/agency/criminal/civil procedure flags.
- Feed those fields into the statistical baseline alongside justice x issue interactions.
- Run on v6 once, score, compare to qwen3.6, qwen2.5 72B, always-first-party, and behavioral interactions.
- Audit before inspecting misses.
