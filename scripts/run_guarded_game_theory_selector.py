#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl
from scotus_sim.statistical_baselines import read_feature_map


DEFAULT_CANDIDATES = [
    "coordination_equilibrium",
    "pivotal_median_game",
    "minimum_winning_coalition",
    "minimax_regret",
    "unanimity_pressure",
]
BASELINE = "behavioral_baseline"


def fold_year(fold_id: str) -> int:
    return int(fold_id.removeprefix("rolling_year_"))


def prediction_path(prediction_root: Path, fold_id: str, candidate: str) -> Path:
    return prediction_root / "predictions" / f"{fold_id}_{candidate}.jsonl"


def load_maps(prediction_root: Path, fold_ids: list[str], candidates: list[str]) -> dict[str, dict[str, dict]]:
    maps: dict[str, dict[str, dict]] = {}
    for fold_id in fold_ids:
        fold_maps = {}
        for candidate in [BASELINE, *candidates]:
            path = prediction_path(prediction_root, fold_id, candidate)
            if not path.exists():
                continue
            fold_maps[candidate] = {
                (row["case_id"], row["justice_slug"]): row
                for row in read_jsonl(path)
            }
        maps[fold_id] = fold_maps
    return maps


def segment_keys(row: dict, feature_map: dict[str, dict]) -> list[str]:
    keys = [f"justice={row.get('justice_slug', '')}", f"cohort={row.get('cohort', '')}"]
    for tag in row.get("issue_tags", []) or []:
        tag = str(tag).strip().lower()
        keys.append(f"issue={tag}")
        keys.append(f"justice_issue={row.get('justice_slug', '')}|{tag}")
    features = feature_map.get(row.get("case_id"), {})
    for key, value in sorted(features.items()):
        if not key.startswith("oral_argument_"):
            continue
        if key.endswith("_question_bucket") or key.endswith("_turn_bucket"):
            continue
        text = str(value).strip().lower().replace(" ", "_")
        if text and text != "unclear":
            keys.append(f"oral={key}:{text}")
            keys.append(f"justice_oral={row.get('justice_slug', '')}|{key}:{text}")
    return [key for key in keys if key and not key.endswith("=")]


def prior_fold_ids(fold_id: str, fold_ids: list[str]) -> list[str]:
    year = fold_year(fold_id)
    return [candidate for candidate in fold_ids if fold_year(candidate) < year]


def build_segment_stats(
    maps: dict[str, dict[str, dict]],
    prior_ids: list[str],
    candidates: list[str],
    feature_map: dict[str, dict],
) -> dict[str, dict[str, dict[str, int]]]:
    stats: dict[str, dict[str, dict[str, int]]] = defaultdict(
        lambda: defaultdict(lambda: {"benefit": 0, "harm": 0, "support": 0})
    )
    for fold_id in prior_ids:
        baseline_rows = maps.get(fold_id, {}).get(BASELINE, {})
        for key, baseline_row in baseline_rows.items():
            for segment in segment_keys(baseline_row, feature_map):
                for candidate in candidates:
                    row = maps.get(fold_id, {}).get(candidate, {}).get(key)
                    if not row or row.get("predicted_vote") == baseline_row.get("predicted_vote"):
                        continue
                    bucket = stats[segment][candidate]
                    bucket["support"] += 1
                    if row.get("correct") and not baseline_row.get("correct"):
                        bucket["benefit"] += 1
                    elif baseline_row.get("correct") and not row.get("correct"):
                        bucket["harm"] += 1
    return stats


def choose_candidate(
    baseline_row: dict,
    row_maps: dict[str, dict],
    key: tuple[str, str],
    segment_stats: dict[str, dict[str, dict[str, int]]],
    candidates: list[str],
    feature_map: dict[str, dict],
    *,
    min_support: int,
    min_net_gain: int,
    min_precision: float,
) -> tuple[str, dict | None]:
    best = None
    for segment in segment_keys(baseline_row, feature_map):
        for candidate in candidates:
            row = row_maps.get(candidate, {}).get(key)
            stats = segment_stats.get(segment, {}).get(candidate)
            if not row or not stats or row.get("predicted_vote") == baseline_row.get("predicted_vote"):
                continue
            net = stats["benefit"] - stats["harm"]
            precision = stats["benefit"] / stats["support"] if stats["support"] else 0.0
            if stats["support"] < min_support or net < min_net_gain or precision < min_precision:
                continue
            score = (net, precision, stats["benefit"], -stats["harm"], stats["support"])
            if best is None or score > best[0]:
                best = (score, candidate, segment, dict(stats), row)
    if best is None:
        return baseline_row.get("predicted_vote", "first_party"), None
    return best[4].get("predicted_vote", "first_party"), {
        "candidate": best[1],
        "segment": best[2],
        "stats": best[3],
    }


def clone_prediction(baseline_row: dict, vote: str, selected: dict | None) -> dict:
    row = dict(baseline_row)
    row["model"] = "guarded_game_theory_selector"
    row["predicted_vote"] = vote
    row["correct"] = vote == row.get("actual_vote")
    row["probability_first_party"] = 1.0 if vote == "first_party" else 0.0
    row["confidence"] = max(float(row.get("confidence") or 0.5), 0.51) if selected else row.get("confidence", 0.5)
    row["guarded_game_theory_selector"] = {
        "selected": selected,
        "used_baseline": selected is None,
    }
    row["response"] = "SIMULATED EDUCATIONAL OUTPUT: guarded game-theory selector."
    return row


def run_selector(
    prediction_root: Path,
    feature_map_path: Path | None,
    candidates: list[str],
    *,
    min_support: int,
    min_net_gain: int,
    min_precision: float,
    output_dir: Path,
) -> dict:
    fold_ids = sorted(
        [path.name.removesuffix(f"_{BASELINE}.jsonl") for path in (prediction_root / "predictions").glob(f"*_{BASELINE}.jsonl")],
        key=fold_year,
    )
    feature_map = read_feature_map(feature_map_path)
    maps = load_maps(prediction_root, fold_ids, candidates)
    results = []
    for fold_id in fold_ids:
        prior_ids = prior_fold_ids(fold_id, fold_ids)
        segment_stats = build_segment_stats(maps, prior_ids, candidates, feature_map)
        rows = []
        row_maps = maps.get(fold_id, {})
        for key, baseline_row in sorted(row_maps.get(BASELINE, {}).items()):
            vote, selected = choose_candidate(
                baseline_row,
                row_maps,
                key,
                segment_stats,
                candidates,
                feature_map,
                min_support=min_support,
                min_net_gain=min_net_gain,
                min_precision=min_precision,
            )
            rows.append(clone_prediction(baseline_row, vote, selected))
        prediction_out = output_dir / "predictions" / f"{fold_id}_guarded_game_theory_selector.jsonl"
        score_out = output_dir / "scores" / f"{fold_id}_guarded_game_theory_selector.json"
        write_jsonl(prediction_out, rows)
        score = score_predictions(rows)
        score_out.parent.mkdir(parents=True, exist_ok=True)
        score_out.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
        switch_count = sum(1 for row in rows if not row["guarded_game_theory_selector"]["used_baseline"])
        results.append(
            {
                "accuracy": score["overall"]["accuracy"],
                "correct": score["overall"]["correct"],
                "fold_id": fold_id,
                "score": str(score_out),
                "switch_count": switch_count,
                "total": score["overall"]["total"],
            }
        )
    return summarize(results, maps, fold_ids)


def summarize(results: list[dict], maps: dict[str, dict[str, dict]], fold_ids: list[str]) -> dict:
    baseline_correct = 0
    baseline_total = 0
    candidate_correct = 0
    candidate_total = 0
    folds = {}
    for result in results:
        fold_id = result["fold_id"]
        baseline_rows = maps.get(fold_id, {}).get(BASELINE, {}).values()
        baseline_score = score_predictions(list(baseline_rows))["overall"]
        baseline_correct += baseline_score["correct"]
        baseline_total += baseline_score["total"]
        candidate_correct += result["correct"]
        candidate_total += result["total"]
        folds[fold_id] = {
            "baseline_correct": baseline_score["correct"],
            "correct": result["correct"],
            "delta_vs_behavioral": result["correct"] - baseline_score["correct"],
            "switch_count": result["switch_count"],
            "total": result["total"],
        }
    deltas = {fold_id: folds[fold_id]["delta_vs_behavioral"] for fold_id in fold_ids}
    return {
        "aggregate": {
            "behavioral_baseline": {
                "accuracy": baseline_correct / baseline_total if baseline_total else None,
                "correct": baseline_correct,
                "total": baseline_total,
            },
            "guarded_game_theory_selector": {
                "accuracy": candidate_correct / candidate_total if candidate_total else None,
                "correct": candidate_correct,
                "delta_vs_behavioral": candidate_correct - baseline_correct,
                "total": candidate_total,
            },
        },
        "fold_deltas_vs_behavioral": deltas,
        "folds": folds,
        "promotion_guard": {
            "passed": candidate_correct > baseline_correct and all(delta >= 0 for delta in deltas.values()),
            "rule": "selector must improve aggregate behavioral accuracy and avoid negative fold transfer",
        },
    }


def render_markdown(summary: dict, title: str) -> str:
    baseline = summary["aggregate"]["behavioral_baseline"]
    candidate = summary["aggregate"]["guarded_game_theory_selector"]
    lines = [
        f"# {title}",
        "",
        "## Aggregate",
        "",
        f"- `behavioral_baseline`: {baseline['correct']}/{baseline['total']} ({baseline['accuracy']:.2%})",
        (
            f"- `guarded_game_theory_selector`: {candidate['correct']}/{candidate['total']} "
            f"({candidate['accuracy']:.2%}), delta {candidate['delta_vs_behavioral']:+d}"
        ),
        f"- Promotion guard passed: {str(summary['promotion_guard']['passed']).lower()}",
        "",
        "## Fold Deltas",
        "",
    ]
    for fold_id, delta in sorted(summary["fold_deltas_vs_behavioral"].items()):
        switches = summary["folds"][fold_id]["switch_count"]
        lines.append(f"- `{fold_id}`: {delta:+d}, switches {switches}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run prior-fold guarded selector over game-theory predictions.")
    parser.add_argument("--prediction-root", type=Path, required=True)
    parser.add_argument("--case-features", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--title", default="Guarded Game Theory Selector")
    parser.add_argument("--candidate", action="append", default=[])
    parser.add_argument("--min-support", type=int, default=12)
    parser.add_argument("--min-net-gain", type=int, default=2)
    parser.add_argument("--min-precision", type=float, default=0.58)
    args = parser.parse_args()

    summary = run_selector(
        args.prediction_root,
        args.case_features,
        args.candidate or DEFAULT_CANDIDATES,
        min_support=args.min_support,
        min_net_gain=args.min_net_gain,
        min_precision=args.min_precision,
        output_dir=args.output_dir,
    )
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary, args.title), encoding="utf-8")
    print(json.dumps({"summary": str(args.summary_output), "markdown": str(args.markdown_output)}, indent=2))


if __name__ == "__main__":
    main()
