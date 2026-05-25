# SCOTUS Agent Simulation Prototype

Local educational/research prototype for simulating the current U.S. Supreme Court with one
justice-agent per currently serving justice.

Every output is a simulation. It should be treated as a source-grounded research exercise, not as a
prediction of any real justice's vote.

## Current Status

This repository began in an empty workspace. See
`docs/repository_assessment.md` for the initial inspection notes and M5 Max check.

For a student-facing start guide, see `docs/annie_zhao_start_here.md`. For public prediction
posts, use `docs/annie_release_checklist.md` before anything goes live. These docs summarize
the current predictive capabilities, the experiment log, and the workflow for running simulated
predictions on pending Supreme Court cases.

Implemented in this scaffold:

- Dataset folder structure under `data/`
- Metadata JSONL schema
- Seed source collection
- Robots-aware downloader
- HTML/PDF/TXT extraction and cleaning
- Chunking
- Per-justice JSONL vector indexes using Ollama embeddings
- Basic retrieval module
- Basic justice-agent class
- CLI simulation prototype
- Dataset coverage report

## Setup

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install ".[dev]"
```

The default Ollama endpoint is the M5 Max:

```sh
export OLLAMA_BASE_URL=http://georges-macbook-pro:11434
export SCOTUS_EMBED_MODEL=bge-m3:latest
export SCOTUS_GENERATE_MODEL=llama3.3:70b-instruct-q4_K_M
```

## Data Layout

```text
data/
  raw/
    justice_name/
  processed/
    justice_name/
  metadata/
    justice_name.jsonl
  indexes/
    justice_name/
```

The generated raw corpus, processed text, and indexes are ignored by Git by default.

## Pipeline

1. Collect seed metadata:

```sh
python -m scotus_sim.collect_sources
```

2. Download public documents when robots.txt allows:

```sh
python -m scotus_sim.download --limit 5
```

3. Extract and clean text:

```sh
python -m scotus_sim.extract_text
```

4. Chunk documents:

```sh
python -m scotus_sim.chunking
```

5. Create per-justice indexes using M5 Max Ollama embeddings:

```sh
python -m scotus_sim.indexing --ollama-url http://georges-macbook-pro:11434
```

6. Inspect coverage:

```sh
python -m scotus_sim.coverage
```

## CLI Simulation

Run a small smoke test with a subset of justices:

```sh
python -m scotus_sim.cli \
  --justices john_roberts,elena_kagan \
  --facts "A city denies a permit for a public demonstration in a central park." \
  --question "Whether the denial violates the First Amendment." \
  --legal-text "Congress shall make no law ... abridging the freedom of speech." \
  --precedents "Ward v. Rock Against Racism; Reed v. Town of Gilbert" \
  --output output/simulation.md
```

If no index exists yet, the CLI still runs, but it reports low confidence and no retrieved snippets.
For fast retrieval-only smoke tests, add `--no-generate`.

## Metadata

See `docs/metadata_schema.md`. Each metadata line includes:

- justice
- title
- date
- role
- court or publication source
- topic tags
- URL
- citation
- text path
- reliability level
- notes

## Architecture

See `docs/architecture.md`.

## Handoff

See `TODO.md` for the next Claude/Codex work items. The most important next step is expanding
`config/source_seeds.json` beyond official biography pages into real writings: SCOTUS opinions,
lower-court opinions, confirmation materials, speeches, academic writing, and official archives.

## Roberts/Kagan Pilot

The Roberts/Kagan research-grade pilot dataset has been built and indexed locally. See
`docs/pilot_dataset_report.md` and `output/pilot_dataset_report.json`.

## Full Court Dataset

All nine justices now have local public-text corpora and per-justice vector indexes. See
`docs/full_court_dataset_report.md` and `output/full_court_dataset_report.json`.

## Deep Dataset Pass

The first DEEP dataset pass adds GovInfo confirmation-hearing metadata, official SCOTUS speeches
where available, and metadata-only book/article records for copyrighted or license-sensitive
materials. See `docs/deep_dataset_report.md` and `output/deep_dataset_report.json`.

Useful commands:

```sh
PYTHONPATH=src .venv/bin/python -m scotus_sim.collect_deep_sources
PYTHONPATH=src .venv/bin/python -m scotus_sim.download --topic-tag deep
PYTHONPATH=src .venv/bin/python -m scotus_sim.extract_text
PYTHONPATH=src .venv/bin/python -m scotus_sim.chunking
PYTHONPATH=src .venv/bin/python -m scotus_sim.indexing --ollama-url http://georges-macbook-pro:11434 --model bge-m3:latest
PYTHONPATH=src .venv/bin/python -m scotus_sim.deep_report
```

## Deep Inference Pass

The deep inference layer uses the M5 Max to parse high-value documents into structured reasoning
notes and per-justice synthesis profiles. It does not replace the raw corpus or benchmark score;
it creates a source-grounded profile substrate for later retrieval and prompt-policy iterations.

```sh
SCOTUS_NUM_PREDICT=3072 PYTHONPATH=src .venv/bin/python -m scotus_sim.deep_inference \
  --ollama-url http://georges-macbook-pro:11434 \
  --model qwen3.6:35b \
  --temperature 0 \
  --seed 7 \
  --limit-docs 6 \
  --resume
```

Outputs:

- `output/deep_inference/manifest.json`
- `output/deep_inference/<justice>_documents.jsonl`
- `output/deep_inference/<justice>_profile.json`
- `docs/deep_profiles/<justice>.md`

## Evaluation Harness

Option B backtesting is scaffolded. It includes all nine justices, applies a per-case temporal
retrieval cutoff, and reports mature versus cold-start cohorts. See `docs/evaluation_design.md`.
Current qwen35 results are summarized in `docs/evaluation_results_v1.md`.

The calibrated `cases_v2` correction loop is frozen in
`evaluation/policies/frozen_cases_v2_policy_manifest.json`. Treat that result as in-sample only.
Held-out evaluation now starts with `evaluation/cases_v3_holdout.jsonl`; see
`docs/heldout_evaluation_protocol.md` before interpreting any accuracy numbers.

Prompt modules can now be activated explicitly for controlled experiments. The baseline run stays
unchanged unless you pass `--prompt-module`. See `docs/modular_evaluation.md`.

Smoke test:

```sh
PYTHONPATH=src .venv/bin/python -m scotus_sim.evaluation run \
  --cases evaluation/cases.sample.jsonl \
  --output output/backtests/predictions_smoke.jsonl \
  --no-generate

PYTHONPATH=src .venv/bin/python -m scotus_sim.evaluation score \
  --predictions output/backtests/predictions_smoke.jsonl \
  --output output/backtests/score_smoke.json
```

Useful commands:

```sh
PYTHONPATH=src .venv/bin/python -m scotus_sim.collect_sources --seeds config/pilot_sources.json
PYTHONPATH=src .venv/bin/python -m scotus_sim.collect_courtlistener --justice john_roberts
PYTHONPATH=src .venv/bin/python -m scotus_sim.collect_courtlistener --justice elena_kagan
PYTHONPATH=src .venv/bin/python -m scotus_sim.download --justice john_roberts
PYTHONPATH=src .venv/bin/python -m scotus_sim.download --justice elena_kagan
PYTHONPATH=src .venv/bin/python -m scotus_sim.extract_text --justice john_roberts
PYTHONPATH=src .venv/bin/python -m scotus_sim.extract_text --justice elena_kagan
PYTHONPATH=src .venv/bin/python -m scotus_sim.chunking --justice john_roberts
PYTHONPATH=src .venv/bin/python -m scotus_sim.chunking --justice elena_kagan
PYTHONPATH=src .venv/bin/python -m scotus_sim.indexing --justice john_roberts --ollama-url http://georges-macbook-pro:11434 --model bge-m3:latest
PYTHONPATH=src .venv/bin/python -m scotus_sim.indexing --justice elena_kagan --ollama-url http://georges-macbook-pro:11434 --model bge-m3:latest
PYTHONPATH=src .venv/bin/python -m scotus_sim.pilot_report
```
