# AlphaGo/Self-Play Lessons For SCOTUS Simulation

Source video: https://youtu.be/X_ZVSPcZhtw

Local artifacts:

- Transcript, Whisper large-v3: `research/video_transcripts/X_ZVSPcZhtw_whisper_large_v3.txt`
- Timestamped transcript JSON: `research/video_transcripts/X_ZVSPcZhtw_whisper_large_v3.json`
- Chunked breakthrough extraction: `research/video_transcripts/X_ZVSPcZhtw_breakthrough_chunks.jsonl`
- First gate-distillation dataset: `output/gate_distillation_examples_v1.jsonl`

Note: the transcript is locally generated from audio with MLX Whisper, not an official YouTube transcript. Treat wording as approximate and use the source video for exact phrasing.

## Core Translation

The most useful idea is not "use RL" in the abstract. It is:

> Convert unstable long-horizon prediction into a loop where search generates better labels, the model learns those labels, and a fast outer-loop evaluator decides whether the change truly helped.

For this project, the analogue is:

1. Treat each justice prediction as a state/action/value problem.
2. Use richer search or deliberation to generate candidate legal frames.
3. Score those frames with a frozen evaluator and known historical outcomes.
4. Distill only the interventions that improve held-out or replay benchmarks.
5. Keep failed probes in the log so we learn which "good ideas" do not stack.

## Breakthroughs To Reframe

### 1. Deterministic Scoring Before Clever Training

The video contrasts ambiguous human scoring with machine-usable rules. The lesson is that a system improves only when the reward signal is unambiguous enough to trust.

SCOTUS application:

- Keep a frozen benchmark and explicit side mapping for every case.
- Separate clean unseen accuracy from tuned replay artifacts.
- Add richer but still deterministic sub-scores: side mapping accuracy, case-axis accuracy, vote distribution calibration, citation support, and module-regression count.

Immediate project fit:

- Our current strongest loop is the cached module gate because it measures exact row-level improvements and regressions.
- The next scoring improvement should not be a bigger prompt. It should be a better judge of when a module should activate.

### 2. Search As A Label Improver

AlphaGo uses search to create a better policy target than the raw network. The search result becomes training data.

SCOTUS application:

- Generate several candidate case frames: statutory text, procedural posture, historical practice, institutional administrability, rights/remedy, and side-label traps.
- Let each justice-agent score the frames before producing a final vote.
- Store the frame that produced the correct vote as an improved label for future module gating.

This reframes our current work:

- The hand-written row-specific gates are acting like manual search labels.
- We should turn that into an automated `case_axis_search` module that proposes and tests frames before the final justice vote.

### 3. Policy/Value Split

AlphaGo separates "what move should I consider?" from "how good is this state?".

SCOTUS application:

- Policy head analogue: which legal frame, precedent packet, and argument path should the justice consider?
- Value head analogue: estimated probability that this justice votes `first_party` or `second_party` under that frame.

Useful diagnostic:

- If the model chooses `second_party` but its own frame-level value analysis says the justice is more likely `first_party`, flag the row for re-evaluation.
- Current persistent misses, especially Kavanaugh and Bost, may be policy/value inconsistency rather than missing data.

### 4. Warm Start From Strong Experts

The video emphasizes avoiding random starts. AlphaGo Lee used expert games; later projects use stronger existing bots.

SCOTUS application:

- Start from the current best benchmark artifact, justice profiles, and known successful gates.
- Use historical SCOTUS and lower-court votes as expert demonstrations.
- Use the current 87/108 controlled artifact as a teacher-policy library, not as a clean accuracy claim.

Immediate project fit:

- Do not widen all guidance globally. Keep using narrow gates, then replay them as candidate teacher examples on fresh splits.

### 5. Low-Variance Supervision Beats Naive RL

The video warns that rewarding an entire winning trajectory is too noisy because most actions were not decisive.

SCOTUS application:

- Do not train only on final correct/incorrect vote labels.
- Record intermediate labels: case frame, side mapping, decisive legal hinge, justice-specific trap, retrieved source class, confidence, and final vote.
- Learn which intermediate decision changed a wrong vote into a correct one.

Immediate project fit:

- Every successful gate should become a structured training example:
  - case family
  - justice
  - baseline wrong frame
  - corrected frame
  - changed vote
  - regression risk

### 6. Diversity And Curriculum Prevent Collapse

Self-play can collapse if it keeps seeing the same easy or early-ending states.

SCOTUS application:

- Build a curriculum from simple statutory cases to hard cross-ideological cases.
- Force representation of awkward coalitions, procedural oddities, and cases where ideology misleads.
- Keep "near miss" states: the exact wrong frame that caused a miss, plus the corrected frame.

Immediate project fit:

- Bost, Bowe, Ellingburg, Berk, Barrett, and Chiles should be treated as curriculum clusters, not just one-off misses.

### 7. Test-Time Compute Is A Budget Knob

The video frames training compute and inference/search compute as tradeable.

SCOTUS application:

- Easy rows use the baseline justice-agent.
- Close or historically unstable rows get a larger search budget: multiple frames, adversarial best responses, and consistency checks.
- Kavanaugh rows should probably receive a higher default search budget because he is the largest current miss cluster.

Immediate project fit:

- Add a `search_budget` field per case/justice row.
- Trigger deeper search for rows with low confidence, high disagreement between modules, or historical miss patterns.

### 8. LLMs Are Good Local Optimizers, Weak Strategic Governors

The video treats LLM coding agents as strong experiment grinders but not reliable high-level research directors.

SCOTUS application:

- Let overnight loops grind narrow interventions.
- Keep a human-readable experiment thesis and stopping rules.
- Require every promoted intervention to pass regression checks and be logged.

Immediate project fit:

- Our experiment log is essential, but the next upgrade is to make interventions more reusable and less hand-written.

## Proposed Architecture Upgrade

Add a teacher-search layer before the current justice-agent vote:

```text
case packet
  -> case_axis_search
  -> candidate frames
  -> justice_value_estimator
  -> adversarial_best_response
  -> policy/value consistency check
  -> final vote
  -> score + log + optional distillation example
```

The point is not to make every run slower. The point is to use deeper deliberation only where the fast model is uncertain or historically brittle.

## Highest-Value Experiments

1. `case_axis_search_v1`

Generate 3-5 candidate frames per case, choose the frame with the strongest justice-specific value estimate, and compare against the current v14 best.

2. `policy_value_consistency_v1`

Require the model to output both final vote and side probabilities. If final vote conflicts with probabilities or confidence is low, rerun with a reframing prompt.

3. `best_response_advocates_v1`

Create fixed first-party and second-party advocate modules. Each justice-agent responds to the strongest opposing argument before final vote.

4. `gate_distillation_dataset_v1`

Convert successful gates into structured examples: baseline miss, corrected frame, justice, issue tags, and regression result.

Initial artifact created:

- `output/gate_distillation_examples_v1.jsonl`
- 18 positive, zero-regression correction examples extracted from the experiment log.
- Covered cases: Barrett, Berk, Bowe, Chiles, Hain, and Villarreal.

5. `search_budget_router_v1`

Allocate deeper search only for high-risk rows. Start with Kavanaugh, Bost, Bowe, Ellingburg, Berk, Barrett, and residual Chiles.

## Current Benchmark Context

Current controlled cached best after the latest Chiles/Roberts gate:

- Score: 87/108, 80.56%
- Best predictions: `output/backtests/predictions_cases_v5_merits_predeclared_module_gate_v14_chiles_roberts_cached_qwen36_m5max_seed7_temp0.jsonl`

Remaining miss clusters:

- Bost: 6
- Bowe: 4
- Ellingburg: 4
- Berk: 3
- Barrett: 3
- Chiles: 1

The next meaningful improvement should be less like "write another bespoke gate" and more like "automate the discovery of the gate that a bespoke prompt has been doing by hand."
