# SCOTUS Prediction Project: Start Here For Annie Zhao

This is a local research prototype for simulated Supreme Court vote-side forecasting. It is built for educational analysis. It should never be described as a certain prediction of any justice's real vote.

Every public-facing prediction should say: simulated, educational, pre-decision, source-grounded, and uncertain.

Before posting anything public, use `docs/annie_release_checklist.md`.

## 1. Current Predictive Capabilities

The clean default position is conservative: no candidate is promoted into the default predictor yet.

Current benchmark position:

| Benchmark | Current Null | Score |
|---|---:|---:|
| Rolling V3, 2020-2025 vote-side rows | `always_first_party` | 1936/3005, 64.43% |
| Rolling V4, 2012-2018 vote-side rows | `always_first_party` | 1691/2656, 63.67% |
| V8 balanced packet split | `always_first_party` | 54/108, 50.00% |

What this means:

- The strongest clean baseline is still the simple `always_first_party` null.
- Several models beat the null in one setting, then fail transfer or fold stability in another setting.
- Oral-argument features can improve aggregate accuracy after oral argument, but they are unstable by fold.
- The repo currently treats oral modules as optional post-argument overlays. The clean default remains the transparent baseline.

Best optional post-argument overlays:

| Module | Best Observed Lift | Status |
|---|---:|---|
| `availability_volume` | V3 +20 votes over no-oral | Optional overlay with fold-risk warning |
| `questions_only` | V4 +30 votes over no-oral | Optional overlay with fold-risk warning |
| `raw_oral_v1` | V4 +27 votes over no-oral | Optional overlay with fold-risk warning |

Best summary documents:

- `docs/cross_benchmark_scorecard_v1.md`
- `docs/cross_benchmark_scorecard_v2.md`
- `docs/rolling_benchmark_validation_status_v1.md`
- `docs/oral_module_status_report_v1.md`
- `docs/scotus_experimentation_summary.html`

## 2. Changelog And Experiments

The project has run several families of experiments:

- Justice-agent dataset building from public writings.
- Good-research and deep-data source collection for all current justices.
- Retrieval and local Ollama-based justice-agent simulation.
- Held-out merits prediction packets.
- Rolling benchmarks across past terms.
- Structured statistical baselines.
- Case-characterization modules.
- Docket and brief-derived features.
- Oral-argument transcript ingestion.
- Deterministic oral features.
- LLM oral extraction.
- Selector, portfolio, game-theory, calibration, and outside-box module sweeps.
- Leakage and overfit audits.
- Cross-benchmark promotion scoring.

Main logs:

- `docs/experiment_log.md`: chronological experiment log.
- `output/experiments.jsonl`: machine-readable experiment ledger, generated locally and ignored by Git.
- `docs/cross_benchmark_scorecard_v1.md`: current promotion gate summary.

Current conclusion:

- No default predictive model is ready to claim superiority over the null across the clean benchmarks.
- The research value is now in careful validation and honest error accounting.
- Public posts should present the baseline and any optional module as separate simulated views.

## 3. Download And Run The Repo

Install requirements:

```sh
git clone https://github.com/counselorjay/scotus-justice-agent-sim.git
cd scotus-justice-agent-sim
python3 -m venv .venv
source .venv/bin/activate
python -m pip install ".[dev]"
```

Run a basic test:

```sh
PYTHONPATH=src .venv/bin/python -m pytest tests/test_build_cross_benchmark_scorecard.py
PYTHONPATH=src .venv/bin/python scripts/build_cross_benchmark_scorecard.py
```

The repo excludes large local caches, raw PDFs, extracted transcript text, vector indexes, and generated `output/` files. Annie can regenerate those later if needed.

## 4. Create A Pending Trump Case File

Copy the template:

```sh
mkdir -p evaluation/annie
cp evaluation/templates/upcoming_cases_template.jsonl evaluation/annie/upcoming_trump_cases.jsonl
```

Edit `evaluation/annie/upcoming_trump_cases.jsonl`.

Rules for pending cases:

- Use only pre-decision sources.
- Good sources: supremecourt.gov docket pages, merits briefs, question presented, Oyez, SCOTUSblog case pages, and lower-court opinions.
- Do not include the Supreme Court opinion, vote count, syllabus, post-decision commentary, or any outcome-coded label.
- Set `side_labels.first_party` and `side_labels.second_party` carefully. The model predicts one side, so the side mapping matters.
- Leave `actual_votes` empty until the decision is released.

## 5. Run A Transparent Baseline Prediction

Run the primary null:

```sh
mkdir -p output/annie

PYTHONPATH=src .venv/bin/python -m scotus_sim.statistical_baselines baseline \
  --cases evaluation/annie/upcoming_trump_cases.jsonl \
  --training-cases evaluation/scdb_rolling_cases_2010_2017_current_justice_votes.jsonl \
  --training-cases evaluation/scdb_rolling_cases_2018_2024_current_justice_votes.jsonl \
  --strategy always_first_party \
  --output output/annie/trump_predictions_always_first.jsonl \
  --score-output output/annie/trump_predictions_always_first_score.json
```

Run the behavioral interaction model as a comparison:

```sh
PYTHONPATH=src .venv/bin/python -m scotus_sim.statistical_baselines baseline \
  --cases evaluation/annie/upcoming_trump_cases.jsonl \
  --training-cases evaluation/scdb_rolling_cases_2010_2017_current_justice_votes.jsonl \
  --training-cases evaluation/scdb_rolling_cases_2018_2024_current_justice_votes.jsonl \
  --strategy behavioral_interactions \
  --output output/annie/trump_predictions_behavioral.jsonl \
  --score-output output/annie/trump_predictions_behavioral_score.json
```

For pending cases, ignore the score file until actual votes are added after decision. The prediction rows are still useful.

View predictions:

```sh
python -m json.tool output/annie/trump_predictions_always_first.jsonl | head -80
```

If `json.tool` complains because JSONL has one object per line, inspect with:

```sh
head -n 20 output/annie/trump_predictions_always_first.jsonl
```

## 6. Suggested Public Prediction Format

Use this structure for each case:

```text
SIMULATED SCOTUS FORECAST, EDUCATIONAL ONLY

Case: [Case name]
Forecast date: [date]
Model view: always_first_party baseline
Predicted winning side: [first_party or second_party label]
Justice-level vote table: [brief summary]

Confidence: [low / medium / high from model confidence, if used]
Sources used: [docket link, briefs link, lower-court link]

This is a research simulation, not legal advice or a claim about actual votes.
```

Good posting discipline:

- Include the date of the prediction.
- Link the repo or a public methodology note.
- Keep a running record of predictions before decisions come out.
- After decisions, post a follow-up with actual result, correct/incorrect status, and what the model missed.

## 7. Create An X/Twitter Account

Manual setup:

1. Go to `https://x.com/i/flow/signup`.
2. Create a project account with a neutral handle, for example `@SCOTUSSimResearch`, `@CourtForecastLab`, or another available name.
3. Bio suggestion:

```text
Educational Supreme Court forecasting project. Simulated predictions only. Source-grounded, pre-decision, and uncertainty-labeled.
```

4. Pin a methodology post with:
   - GitHub repo link.
   - Current benchmark summary.
   - Warning that outputs are simulated.
   - Statement that the project is for educational/research use.

5. Post each forecast before decision day and archive the timestamp.

Avoid:

- Stating that the model predicts actual votes with certainty.
- Using post-decision information in a pre-decision forecast.
- Posting uncited claims.
- Presenting optional oral-argument overlays as the default model.

## 8. Publication Next Steps

After Annie has a small set of timestamped public predictions, she should reach out to Jay about turning this into a JEI or research publication.

Strong publication angles:

- Why simple null models are hard to beat in Supreme Court forecasting.
- How leakage and post-decision information can inflate apparent accuracy.
- Whether oral-argument signals improve forecasts, and when they fail.
- How to report uncertainty and negative results honestly.
- A student-built reproducibility framework for legal prediction experiments.

Recommended first deliverable:

- 5 to 10 pre-decision forecasts.
- A short methodology note.
- A results table updated after decisions.
- A reflection on misses and model limitations.
