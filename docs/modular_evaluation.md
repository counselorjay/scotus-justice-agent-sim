# Modular Evaluation

This project now supports opt-in prompt modules for controlled prediction experiments. The baseline model path is unchanged. A module is activated only when a run passes `--prompt-module NAME`, which lets us test one additional source of context at a time.

## Current Modules

- `case_guidance`: Existing issue-family guidance derived from predeclared issue tags. `--enable-case-guidance` remains as a compatibility alias.
- `case_characterization`: Structured doctrine, posture, decision-axis, framework, and trap notes stored in the case file under `case_characterization`.
- `side_mapping`: Explicit labels for what `first_party` and `second_party` mean in a case.

The module registry lives in `src/scotus_sim/prompt_modules.py`. New modules should be deterministic by default, cite or preserve their source fields, and stay disabled unless explicitly requested by a benchmark command.

## Build A Case-Characterization Candidate

```sh
PYTHONPATH=src .venv/bin/python scripts/build_v5_case_characterization_candidate.py
```

This writes:

```text
output/backtests/cases_v5_merits_case_characterization.jsonl
```

The candidate file starts from `evaluation/cases_v5_merits_unseen.jsonl`, preserves the original case fields, adds predeclared side labels, and adds structured `case_characterization` objects.

## Case-Level Module Gates

Case files may also include a `prompt_modules` array. These modules are ignored by default and are used only when a run passes `--enable-case-prompt-modules`.
They may also include `prompt_module_exclusions`, keyed by justice slug, to disable specific modules for a justice on a case.

```sh
PYTHONPATH=src .venv/bin/python scripts/build_v5_predeclared_module_gate_candidate.py
```

```sh
PYTHONPATH=src .venv/bin/python -m scotus_sim.evaluation run \
  --cases output/backtests/cases_v5_merits_predeclared_module_gate.jsonl \
  --output output/backtests/predictions_cases_v5_merits_predeclared_module_gate_qwen36_m5max_seed7_temp0.jsonl \
  --ollama-url http://georges-macbook-pro:11434 \
  --model qwen3.6:35b \
  --force-choice \
  --final-only \
  --enable-case-prompt-modules \
  --seed 7 \
  --temperature 0
```

This is the path to use for future checkbox-style experiments: module availability is stored in the case packet, and the run command decides whether to activate those per-case modules.

For lower-variance gate tests, use `module-gate`. It runs only cases whose `prompt_modules` field is non-empty, then splices those predictions into a fixed baseline so unchanged cases are not regenerated.

```sh
PYTHONPATH=src .venv/bin/python -m scotus_sim.evaluation module-gate \
  --cases output/backtests/cases_v5_merits_predeclared_module_gate.jsonl \
  --baseline output/backtests/predictions_cases_v5_merits_unseen_qwen36_m5max_seed7_temp0.jsonl \
  --selected-cases-output output/backtests/cases_v5_merits_predeclared_module_gate_selected.jsonl \
  --predictions-output output/backtests/predictions_cases_v5_merits_predeclared_module_gate_selected_qwen36_m5max_seed7_temp0.jsonl \
  --targeted-score-output output/backtests/score_cases_v5_merits_predeclared_module_gate_selected_qwen36_m5max_seed7_temp0.json \
  --spliced-output output/backtests/predictions_cases_v5_merits_predeclared_module_gate_cached_qwen36_m5max_seed7_temp0.jsonl \
  --spliced-score-output output/backtests/score_cases_v5_merits_predeclared_module_gate_cached_qwen36_m5max_seed7_temp0.json \
  --comparison-output output/backtests/compare_cases_v5_merits_predeclared_module_gate_cached_qwen36_vs_qwen36_baseline.json \
  --ollama-url http://georges-macbook-pro:11434 \
  --model qwen3.6:35b \
  --force-choice \
  --final-only \
  --seed 7 \
  --temperature 0
```

## Run A Modular Benchmark

Baseline-style run, with no prompt modules:

```sh
PYTHONPATH=src .venv/bin/python -m scotus_sim.evaluation run \
  --cases evaluation/cases_v5_merits_unseen.jsonl \
  --output output/backtests/predictions_cases_v5_merits_baseline.jsonl \
  --ollama-url http://georges-macbook-pro:11434 \
  --model qwen3.5:latest \
  --force-choice \
  --final-only \
  --seed 7 \
  --temperature 0
```

Case-characterization run:

```sh
PYTHONPATH=src .venv/bin/python -m scotus_sim.evaluation run \
  --cases output/backtests/cases_v5_merits_case_characterization.jsonl \
  --output output/backtests/predictions_cases_v5_merits_case_characterization_qwen35_m5max_seed7_temp0.jsonl \
  --ollama-url http://georges-macbook-pro:11434 \
  --model qwen3.5:latest \
  --force-choice \
  --final-only \
  --prompt-module case_characterization \
  --seed 7 \
  --temperature 0
```

Case-characterization plus side mapping:

```sh
PYTHONPATH=src .venv/bin/python -m scotus_sim.evaluation run \
  --cases output/backtests/cases_v5_merits_case_characterization.jsonl \
  --output output/backtests/predictions_cases_v5_merits_case_characterization_side_mapping_qwen35_m5max_seed7_temp0.jsonl \
  --ollama-url http://georges-macbook-pro:11434 \
  --model qwen3.5:latest \
  --force-choice \
  --final-only \
  --prompt-module case_characterization \
  --prompt-module side_mapping \
  --seed 7 \
  --temperature 0
```

## Score And Compare

```sh
PYTHONPATH=src .venv/bin/python -m scotus_sim.evaluation score \
  --predictions output/backtests/predictions_cases_v5_merits_case_characterization_qwen35_m5max_seed7_temp0.jsonl \
  --cases output/backtests/cases_v5_merits_case_characterization.jsonl \
  --output output/backtests/score_cases_v5_merits_case_characterization_qwen35_m5max_seed7_temp0.json
```

```sh
PYTHONPATH=src .venv/bin/python -m scotus_sim.evaluation compare \
  --baseline output/backtests/predictions_cases_v5_merits_unseen_qwen35_m5max_seed7_temp0.jsonl \
  --candidate output/backtests/predictions_cases_v5_merits_case_characterization_qwen35_m5max_seed7_temp0.jsonl \
  --cases output/backtests/cases_v5_merits_case_characterization.jsonl \
  --output output/backtests/compare_cases_v5_merits_case_characterization_vs_baseline.json
```

## Experiment Discipline

Use the baseline run as the control. Add one module, score it, compare it, and log the result in `docs/experiment_log.md` and `output/experiments.jsonl`. If a module improves some cases and hurts others, keep the full comparison artifact rather than only preserving the best spliced rows.
