#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

from scotus_sim.evaluation import score_predictions, write_jsonl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_latest_accuracy_methods_v1 import (
    DEFAULT_CANDIDATES,
    NULL_MODEL,
    VOTES,
    clone_with_vote,
    fold_year,
    load_prediction_maps,
    method_portfolio_vote,
    prior_fold_ids,
    segment_keys,
)


def override_stats(
    maps: dict[str, dict[str, dict]],
    prior_ids: list[str],
    candidates: list[str],
) -> tuple[dict[str, int], dict[str, dict[str, int]]]:
    global_stats = {"benefit": 0, "harm": 0, "support": 0}
    segment_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"benefit": 0, "harm": 0, "support": 0})
    for fold_id in prior_ids:
        row_maps = maps.get(fold_id, {})
        null_rows = row_maps.get(NULL_MODEL, {})
        for key, null_row in null_rows.items():
            vote, _meta = method_portfolio_vote(row_maps, key, candidates)
            if vote == null_row.get("predicted_vote") or vote not in VOTES:
                continue
            benefit = vote == null_row.get("actual_vote") and not null_row.get("correct")
            harm = null_row.get("correct") and vote != null_row.get("actual_vote")
            if not benefit and not harm:
                continue
            global_stats["support"] += 1
            if benefit:
                global_stats["benefit"] += 1
            if harm:
                global_stats["harm"] += 1
            for segment in segment_keys(null_row):
                segment_stats[segment]["support"] += 1
                if benefit:
                    segment_stats[segment]["benefit"] += 1
                if harm:
                    segment_stats[segment]["harm"] += 1
    return global_stats, dict(segment_stats)


def net(stats: dict[str, int]) -> int:
    return int(stats.get("benefit", 0)) - int(stats.get("harm", 0))


def eligible(stats: dict[str, int], *, min_support: int, min_net_gain: int, min_precision: float) -> bool:
    support = int(stats.get("support", 0))
    benefit = int(stats.get("benefit", 0))
    if support < min_support or net(stats) < min_net_gain:
        return False
    return (benefit / support) >= min_precision if support else False


def select_vote(
    *,
    null_row: dict,
    portfolio_vote: str,
    global_stats: dict[str, int],
    segment_stats: dict[str, dict[str, int]],
    min_support: int,
    min_net_gain: int,
    min_precision: float,
    mode: str,
) -> tuple[str, dict]:
    if portfolio_vote == null_row.get("predicted_vote"):
        return null_row["predicted_vote"], {"reason": "portfolio_matches_null"}
    if mode == "global":
        if eligible(
            global_stats,
            min_support=min_support,
            min_net_gain=min_net_gain,
            min_precision=min_precision,
        ):
            return portfolio_vote, {"reason": "global_gate", "stats": dict(global_stats)}
        return null_row["predicted_vote"], {"reason": "global_gate_failed", "stats": dict(global_stats)}

    best_segment = None
    for segment in segment_keys(null_row):
        stats = segment_stats.get(segment)
        if not stats:
            continue
        if not eligible(stats, min_support=min_support, min_net_gain=min_net_gain, min_precision=min_precision):
            continue
        score = (net(stats), stats["benefit"], stats["support"], segment)
        if best_segment is None or score > best_segment[0]:
            best_segment = (score, segment, dict(stats))
    if best_segment is None:
        return null_row["predicted_vote"], {"reason": "segment_gate_failed"}
    return portfolio_vote, {"reason": "segment_gate", "segment": best_segment[1], "stats": best_segment[2]}


def run_selector(args: argparse.Namespace) -> dict:
    fold_ids = sorted(
        [path.name.removesuffix("_test.jsonl") for path in args.fold_dir.glob("rolling_year_*_test.jsonl")],
        key=fold_year,
    )
    candidates = args.candidate or DEFAULT_CANDIDATES
    maps = load_prediction_maps(args.prediction_root, fold_ids, candidates)
    baseline_summary = json.loads(args.baseline_summary.read_text(encoding="utf-8"))
    always_first = baseline_summary["aggregate"][NULL_MODEL]
    always_by_fold = {
        fold_id: fold_scores[NULL_MODEL]["correct"]
        for fold_id, fold_scores in baseline_summary["folds"].items()
    }

    method_rows = {"portfolio_global_reliability_gate": [], "portfolio_segment_reliability_gate": []}
    for fold_id in fold_ids:
        priors = prior_fold_ids(fold_id, fold_ids)
        global_stats, segment_stats = override_stats(maps, priors, candidates)
        row_maps = maps[fold_id]
        null_rows = row_maps[NULL_MODEL]
        for key, null_row in null_rows.items():
            portfolio_vote, portfolio_meta = method_portfolio_vote(row_maps, key, candidates)
            for method, mode in [
                ("portfolio_global_reliability_gate", "global"),
                ("portfolio_segment_reliability_gate", "segment"),
            ]:
                vote, gate_meta = select_vote(
                    null_row=null_row,
                    portfolio_vote=portfolio_vote,
                    global_stats=global_stats,
                    segment_stats=segment_stats,
                    min_support=args.min_support,
                    min_net_gain=args.min_net_gain,
                    min_precision=args.min_precision,
                    mode=mode,
                )
                method_rows[method].append(
                    clone_with_vote(
                        null_row,
                        vote,
                        method,
                        {
                            "fold_id": fold_id,
                            "gate": gate_meta,
                            "portfolio": portfolio_meta,
                            "prior_fold_count": len(priors),
                        },
                    )
                )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary = {
        "always_first": always_first,
        "candidate_count": len(candidates),
        "candidates": candidates,
        "methods": {},
        "promotion_guard": {
            "null_model": NULL_MODEL,
            "rule": "candidate must beat always_first_party by at least one vote on every rolling fold",
        },
        "thresholds": {
            "min_net_gain": args.min_net_gain,
            "min_precision": args.min_precision,
            "min_support": args.min_support,
        },
    }
    for method, rows in method_rows.items():
        prediction_path = args.output_dir / f"{method}.jsonl"
        score_path = args.output_dir / f"{method}_score.json"
        write_jsonl(prediction_path, rows)
        score = score_predictions(rows)
        score_path.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
        by_fold = {}
        switch_count = 0
        for row in rows:
            fold_id = row["latest_accuracy_method"]["fold_id"]
            by_fold.setdefault(fold_id, {"correct": 0, "total": 0})
            by_fold[fold_id]["correct"] += int(row["correct"] is True)
            by_fold[fold_id]["total"] += 1
            if row.get("predicted_vote") != "first_party":
                switch_count += 1
        fold_deltas = {
            fold_id: fold_score["correct"] - always_by_fold[fold_id]
            for fold_id, fold_score in sorted(by_fold.items())
        }
        summary["methods"][method] = {
            "accuracy": score["overall"]["accuracy"],
            "correct": score["overall"]["correct"],
            "delta_vs_always_first": score["overall"]["correct"] - always_first["correct"],
            "fold_deltas_vs_always_first": fold_deltas,
            "predictions": str(prediction_path),
            "promotion_guard_passed": all(delta > 0 for delta in fold_deltas.values()),
            "score": str(score_path),
            "switch_count": switch_count,
            "total": score["overall"]["total"],
        }
    return summary


def render_markdown(summary: dict) -> str:
    null = summary["always_first"]
    lines = [
        "# Portfolio Reliability Selector Results",
        "",
        "Predeclared reliability gates for broad portfolio overrides.",
        "Each gate learns only from prior rolling folds.",
        "",
        f"- Always-first reference: {null['correct']}/{null['total']} ({null['accuracy']:.2%})",
        f"- Thresholds: {summary['thresholds']}",
        "",
        "## Results",
        "",
    ]
    for method, result in sorted(summary["methods"].items()):
        lines.append(
            f"- `{method}`: {result['correct']}/{result['total']} ({result['accuracy']:.2%}), "
            f"delta {result['delta_vs_always_first']:+d}, switches {result['switch_count']}, "
            f"guard {result['promotion_guard_passed']}"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run portfolio reliability gates on a rolling vote benchmark.")
    parser.add_argument("--fold-dir", type=Path, required=True)
    parser.add_argument("--prediction-root", type=Path, required=True)
    parser.add_argument("--baseline-summary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--candidate", action="append", default=[])
    parser.add_argument("--min-support", type=int, default=20)
    parser.add_argument("--min-net-gain", type=int, default=3)
    parser.add_argument("--min-precision", type=float, default=0.6)
    args = parser.parse_args()

    summary = run_selector(args)
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary), encoding="utf-8")
    print(json.dumps({"markdown": str(args.markdown_output), "summary": str(args.summary_output)}, indent=2))


if __name__ == "__main__":
    main()
