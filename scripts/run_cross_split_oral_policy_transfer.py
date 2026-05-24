#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


def read_summary(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def aggregate_score(summary: dict, policy: str) -> dict:
    aggregate = summary["aggregate"]
    aggregate_key = {
        "availability_margin": "oral_confidence_margin_gate",
        "questions_only": "behavioral_with_oral_v1",
    }.get(policy, policy)
    if aggregate_key not in aggregate:
        raise KeyError(f"{policy} / {aggregate_key} missing from {summary}")
    score = dict(aggregate[aggregate_key])
    if "delta_vs_baseline" not in score:
        baseline = aggregate.get("baseline") or aggregate.get("behavioral_no_oral")
        if baseline:
            score["delta_vs_baseline"] = score["correct"] - baseline["correct"]
    return score


def policy_delta(summary: dict, policy: str) -> int:
    score = aggregate_score(summary, policy)
    return int(score.get("delta_vs_baseline", 0))


def baseline_score(summary: dict) -> dict:
    aggregate = summary["aggregate"]
    if "baseline" in aggregate:
        return aggregate["baseline"]
    return aggregate["behavioral_no_oral"]


def choose_policy(split: dict[str, dict], policies: list[str]) -> str:
    ranked = sorted(policies, key=lambda policy: (-policy_delta(split[policy], policy), policy))
    return ranked[0]


def evaluate_transfer(train: dict[str, dict], test: dict[str, dict], policies: list[str]) -> dict:
    selected = choose_policy(train, policies)
    oracle = choose_policy(test, policies)
    selected_score = aggregate_score(test[selected], selected)
    oracle_score = aggregate_score(test[oracle], oracle)
    selected_baseline_score = baseline_score(test[selected])
    return {
        "selected_policy": selected,
        "selected_policy_test_score": selected_score,
        "test_oracle_policy": oracle,
        "test_oracle_score": oracle_score,
        "test_baseline_score": selected_baseline_score,
        "regret_vs_test_oracle": int(oracle_score["correct"]) - int(selected_score["correct"]),
    }


def summarize(v3: dict[str, dict], v4: dict[str, dict], policies: list[str]) -> dict:
    return {
        "policies": {
            "v3": {
                policy: aggregate_score(summary, policy)
                for policy, summary in v3.items()
            },
            "v4": {
                policy: aggregate_score(summary, policy)
                for policy, summary in v4.items()
            },
        },
        "transfer": {
            "train_v3_eval_v4": evaluate_transfer(v3, v4, policies),
            "train_v4_eval_v3": evaluate_transfer(v4, v3, policies),
        },
    }


def render_markdown(summary: dict, title: str) -> str:
    lines = [f"# {title}", "", "## Split Scores", ""]
    for split, policies in summary["policies"].items():
        lines.append(f"### {split.upper()}")
        lines.append("")
        for policy, score in sorted(policies.items()):
            lines.append(
                f"- `{policy}`: {score['correct']}/{score['total']} "
                f"({score['accuracy']:.2%}), delta {score.get('delta_vs_baseline', 0):+d}"
            )
        lines.append("")
    lines.append("## Transfer")
    lines.append("")
    for name, result in summary["transfer"].items():
        score = result["selected_policy_test_score"]
        oracle = result["test_oracle_score"]
        lines.append(
            f"- `{name}`: selected `{result['selected_policy']}` scored "
            f"{score['correct']}/{score['total']} ({score['accuracy']:.2%}); "
            f"test oracle `{result['test_oracle_policy']}` scored "
            f"{oracle['correct']}/{oracle['total']} ({oracle['accuracy']:.2%}); "
            f"regret {result['regret_vs_test_oracle']}"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run cross-split oral policy transfer test.")
    parser.add_argument("--v3-availability-margin", type=Path, required=True)
    parser.add_argument("--v3-questions", type=Path, required=True)
    parser.add_argument("--v4-availability-margin", type=Path, required=True)
    parser.add_argument("--v4-questions", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--title", default="Cross-Split Oral Policy Transfer")
    args = parser.parse_args()

    v3 = {
        "availability_margin": read_summary(args.v3_availability_margin),
        "questions_only": read_summary(args.v3_questions),
    }
    v4 = {
        "availability_margin": read_summary(args.v4_availability_margin),
        "questions_only": read_summary(args.v4_questions),
    }
    summary = summarize(v3, v4, ["availability_margin", "questions_only"])
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary, args.title), encoding="utf-8")
    print(json.dumps({"summary": str(args.summary_output), "markdown": str(args.markdown_output)}, indent=2))


if __name__ == "__main__":
    main()
