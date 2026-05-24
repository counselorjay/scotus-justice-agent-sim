#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl


BASELINE_SUFFIX = "behavioral_no_oral"
CANDIDATE_SUFFIX = "behavioral_with_oral_v1"


def fold_year(fold_id: str) -> int:
    return int(fold_id.removeprefix("rolling_year_"))


def fold_id_from_prediction(path: Path, suffix: str) -> str:
    return path.name.removesuffix(f"_{suffix}.jsonl")


def prediction_path(root: Path, fold_id: str, suffix: str) -> Path:
    return root / "predictions" / f"{fold_id}_{suffix}.jsonl"


def load_maps(
    baseline_root: Path,
    candidate_root: Path,
) -> tuple[list[str], dict[str, dict[str, dict[tuple[str, str], dict]]]]:
    fold_ids = sorted(
        [
            fold_id_from_prediction(path, BASELINE_SUFFIX)
            for path in (baseline_root / "predictions").glob(f"*_{BASELINE_SUFFIX}.jsonl")
        ],
        key=fold_year,
    )
    maps: dict[str, dict[str, dict[tuple[str, str], dict]]] = {fold_id: {} for fold_id in fold_ids}
    for fold_id in fold_ids:
        maps[fold_id]["baseline"] = {
            (row["case_id"], row["justice_slug"]): row
            for row in read_jsonl(prediction_path(baseline_root, fold_id, BASELINE_SUFFIX))
        }
        maps[fold_id]["candidate"] = {
            (row["case_id"], row["justice_slug"]): row
            for row in read_jsonl(prediction_path(candidate_root, fold_id, CANDIDATE_SUFFIX))
        }
    return fold_ids, maps


def prior_fold_ids(fold_id: str, fold_ids: list[str], *, prior_window: int) -> list[str]:
    year = fold_year(fold_id)
    priors = [prior for prior in fold_ids if fold_year(prior) < year]
    return priors[-prior_window:] if prior_window else priors


def issue_keys(row: dict) -> list[str]:
    keys = []
    for tag in row.get("issue_tags", []) or []:
        tag_text = str(tag).strip().lower()
        if tag_text:
            keys.append(tag_text)
    return keys


def build_issue_stats(
    maps: dict[str, dict[str, dict[tuple[str, str], dict]]],
    fold_ids: list[str],
) -> dict[str, dict[str, int]]:
    stats: dict[str, dict[str, int]] = defaultdict(lambda: {"benefit": 0, "harm": 0, "support": 0})
    for fold_id in fold_ids:
        baseline_rows = maps[fold_id]["baseline"]
        candidate_rows = maps[fold_id]["candidate"]
        for key, baseline_row in baseline_rows.items():
            candidate_row = candidate_rows.get(key)
            if not candidate_row or candidate_row.get("predicted_vote") == baseline_row.get("predicted_vote"):
                continue
            for issue in issue_keys(baseline_row):
                stats[issue]["support"] += 1
                if candidate_row.get("correct") and not baseline_row.get("correct"):
                    stats[issue]["benefit"] += 1
                elif baseline_row.get("correct") and not candidate_row.get("correct"):
                    stats[issue]["harm"] += 1
    return stats


def risky_issue(
    row: dict,
    stats: dict[str, dict[str, int]],
    *,
    min_support: int,
    min_net_harm: int,
    min_harm_rate: float,
) -> dict | None:
    riskiest = None
    for issue in issue_keys(row):
        issue_stats = stats.get(issue)
        if not issue_stats:
            continue
        net_harm = issue_stats["harm"] - issue_stats["benefit"]
        harm_rate = issue_stats["harm"] / issue_stats["support"] if issue_stats["support"] else 0.0
        if issue_stats["support"] < min_support or net_harm < min_net_harm or harm_rate < min_harm_rate:
            continue
        score = (net_harm, harm_rate, issue_stats["harm"], issue_stats["support"], issue)
        if riskiest is None or score > riskiest[0]:
            riskiest = (score, issue, dict(issue_stats))
    if riskiest is None:
        return None
    return {"issue": riskiest[1], "stats": riskiest[2]}


def clone_row(
    baseline_row: dict,
    candidate_row: dict | None,
    blocked: dict | None,
    *,
    candidate_name: str,
) -> dict:
    source = baseline_row if blocked or not candidate_row else candidate_row
    row = dict(source)
    row["model"] = "issue_regime_oral_gate"
    row["correct"] = row.get("predicted_vote") == row.get("actual_vote")
    row["issue_regime_oral_gate"] = {
        "blocked": blocked,
        "candidate_name": candidate_name,
        "used_baseline": blocked is not None or candidate_row is None,
    }
    row["response"] = "SIMULATED EDUCATIONAL OUTPUT: issue-regime oral risk gate."
    return row


def run_gate(
    baseline_root: Path,
    candidate_root: Path,
    output_dir: Path,
    *,
    candidate_name: str,
    prior_window: int,
    min_support: int,
    min_net_harm: int,
    min_harm_rate: float,
) -> dict:
    fold_ids, maps = load_maps(baseline_root, candidate_root)
    results = []
    for fold_id in fold_ids:
        issue_stats = build_issue_stats(
            maps,
            prior_fold_ids(fold_id, fold_ids, prior_window=prior_window),
        )
        rows = []
        block_count = 0
        baseline_rows = maps[fold_id]["baseline"]
        candidate_rows = maps[fold_id]["candidate"]
        for key, baseline_row in sorted(baseline_rows.items()):
            candidate_row = candidate_rows.get(key)
            blocked = None
            if candidate_row and candidate_row.get("predicted_vote") != baseline_row.get("predicted_vote"):
                blocked = risky_issue(
                    baseline_row,
                    issue_stats,
                    min_support=min_support,
                    min_net_harm=min_net_harm,
                    min_harm_rate=min_harm_rate,
                )
            if blocked:
                block_count += 1
            rows.append(clone_row(baseline_row, candidate_row, blocked, candidate_name=candidate_name))
        prediction_out = output_dir / "predictions" / f"{fold_id}_issue_regime_oral_gate.jsonl"
        score_out = output_dir / "scores" / f"{fold_id}_issue_regime_oral_gate.json"
        write_jsonl(prediction_out, rows)
        score = score_predictions(rows)
        score_out.parent.mkdir(parents=True, exist_ok=True)
        score_out.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
        results.append(
            {
                "blocked": block_count,
                "correct": score["overall"]["correct"],
                "fold_id": fold_id,
                "total": score["overall"]["total"],
            }
        )
    return summarize(results, maps, fold_ids, candidate_name)


def correct_count(rows: dict[tuple[str, str], dict]) -> int:
    return sum(1 for row in rows.values() if row.get("correct"))


def summarize(
    results: list[dict],
    maps: dict[str, dict[str, dict]],
    fold_ids: list[str],
    candidate_name: str,
) -> dict:
    baseline_correct = 0
    candidate_correct = 0
    gated_correct = 0
    total = 0
    folds = {}
    for result in results:
        fold_id = result["fold_id"]
        baseline_score = correct_count(maps[fold_id]["baseline"])
        candidate_score = correct_count(maps[fold_id]["candidate"])
        baseline_correct += baseline_score
        candidate_correct += candidate_score
        gated_correct += result["correct"]
        total += result["total"]
        folds[fold_id] = {
            "baseline_correct": baseline_score,
            "blocked": result["blocked"],
            "candidate_correct": candidate_score,
            "candidate_delta_vs_baseline": candidate_score - baseline_score,
            "gate_correct": result["correct"],
            "gate_delta_vs_baseline": result["correct"] - baseline_score,
            "gate_delta_vs_candidate": result["correct"] - candidate_score,
            "total": result["total"],
        }
    deltas = {fold_id: folds[fold_id]["gate_delta_vs_baseline"] for fold_id in fold_ids}
    return {
        "aggregate": {
            "baseline": {
                "accuracy": baseline_correct / total if total else None,
                "correct": baseline_correct,
                "total": total,
            },
            candidate_name: {
                "accuracy": candidate_correct / total if total else None,
                "correct": candidate_correct,
                "delta_vs_baseline": candidate_correct - baseline_correct,
                "total": total,
            },
            "issue_regime_oral_gate": {
                "accuracy": gated_correct / total if total else None,
                "correct": gated_correct,
                "delta_vs_baseline": gated_correct - baseline_correct,
                "delta_vs_candidate": gated_correct - candidate_correct,
                "total": total,
            },
        },
        "fold_deltas_vs_baseline": deltas,
        "folds": folds,
        "promotion_guard": {
            "passed": gated_correct > baseline_correct and all(delta >= 0 for delta in deltas.values()),
            "rule": "gate must improve aggregate behavioral accuracy and avoid negative fold transfer",
        },
    }


def render_markdown(summary: dict, title: str) -> str:
    lines = [f"# {title}", "", "## Aggregate", ""]
    for name, score in summary["aggregate"].items():
        delta = score.get("delta_vs_baseline", 0)
        lines.append(f"- `{name}`: {score['correct']}/{score['total']} ({score['accuracy']:.2%}), delta {delta:+d}")
    lines.extend(["", f"- Promotion guard passed: {str(summary['promotion_guard']['passed']).lower()}", "", "## Fold Deltas", ""])
    for fold_id, fold in sorted(summary["folds"].items()):
        lines.append(
            f"- `{fold_id}`: gate vs baseline {fold['gate_delta_vs_baseline']:+d}, "
            f"gate vs candidate {fold['gate_delta_vs_candidate']:+d}, blocked {fold['blocked']}"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a prior-fold issue-regime oral risk gate.")
    parser.add_argument("--baseline-root", type=Path, required=True)
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--candidate-name", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--title", default="Issue-Regime Oral Gate")
    parser.add_argument("--prior-window", type=int, default=3)
    parser.add_argument("--min-support", type=int, default=6)
    parser.add_argument("--min-net-harm", type=int, default=2)
    parser.add_argument("--min-harm-rate", type=float, default=0.58)
    args = parser.parse_args()

    summary = run_gate(
        args.baseline_root,
        args.candidate_root,
        args.output_dir,
        candidate_name=args.candidate_name,
        prior_window=args.prior_window,
        min_support=args.min_support,
        min_net_harm=args.min_net_harm,
        min_harm_rate=args.min_harm_rate,
    )
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary, args.title), encoding="utf-8")
    print(json.dumps({"summary": str(args.summary_output), "markdown": str(args.markdown_output)}, indent=2))


if __name__ == "__main__":
    main()
