#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl
from scotus_sim.statistical_baselines import read_feature_map


BASELINE = "behavioral_no_oral"
CANDIDATE = "behavioral_with_oral_v1"


def fold_year(fold_id: str) -> int:
    return int(fold_id.removeprefix("rolling_year_"))


def fold_id_from_prediction(path: Path, candidate: str) -> str:
    return path.name.removesuffix(f"_{candidate}.jsonl")


def prediction_path(root: Path, fold_id: str, candidate: str) -> Path:
    return root / "predictions" / f"{fold_id}_{candidate}.jsonl"


def load_prediction_maps(root: Path, fold_ids: list[str]) -> dict[str, dict[str, dict]]:
    loaded = {}
    for fold_id in fold_ids:
        loaded[fold_id] = {}
        for candidate in [BASELINE, CANDIDATE]:
            path = prediction_path(root, fold_id, candidate)
            if path.exists():
                loaded[fold_id][candidate] = {
                    (row["case_id"], row["justice_slug"]): row for row in read_jsonl(path)
                }
    return loaded


def segment_keys(row: dict, feature_map: dict[str, dict]) -> list[str]:
    keys = [f"justice={row.get('justice_slug', '')}", f"cohort={row.get('cohort', '')}"]
    for tag in row.get("issue_tags", []) or []:
        tag_text = str(tag).strip().lower()
        keys.append(f"issue={tag_text}")
        keys.append(f"justice_issue={row.get('justice_slug', '')}|{tag_text}")
    features = feature_map.get(row.get("case_id"), {})
    for key, value in sorted(features.items()):
        if not key.startswith("oral_argument_"):
            continue
        if key.endswith("_turn_bucket"):
            continue
        value_text = str(value).strip().lower().replace(" ", "_")
        if value_text and value_text != "unclear":
            keys.append(f"oral={key}:{value_text}")
            keys.append(f"justice_oral={row.get('justice_slug', '')}|{key}:{value_text}")
    return [key for key in keys if key and not key.endswith("=")]


def prior_fold_ids(fold_id: str, fold_ids: list[str]) -> list[str]:
    year = fold_year(fold_id)
    return [prior for prior in fold_ids if fold_year(prior) < year]


def build_segment_stats(
    maps: dict[str, dict[str, dict]],
    prior_ids: list[str],
    feature_map: dict[str, dict],
) -> dict[str, dict[str, int]]:
    stats: dict[str, dict[str, int]] = defaultdict(lambda: {"benefit": 0, "harm": 0, "support": 0})
    for fold_id in prior_ids:
        baseline_rows = maps.get(fold_id, {}).get(BASELINE, {})
        oral_rows = maps.get(fold_id, {}).get(CANDIDATE, {})
        for key, baseline_row in baseline_rows.items():
            oral_row = oral_rows.get(key)
            if not oral_row or oral_row.get("predicted_vote") == baseline_row.get("predicted_vote"):
                continue
            for segment in segment_keys(baseline_row, feature_map):
                stats[segment]["support"] += 1
                if oral_row.get("correct") and not baseline_row.get("correct"):
                    stats[segment]["benefit"] += 1
                elif baseline_row.get("correct") and not oral_row.get("correct"):
                    stats[segment]["harm"] += 1
    return stats


def choose_oral(
    baseline_row: dict,
    oral_row: dict | None,
    segment_stats: dict[str, dict[str, int]],
    feature_map: dict[str, dict],
    *,
    min_support: int,
    min_net_gain: int,
    min_precision: float,
) -> dict | None:
    if not oral_row or oral_row.get("predicted_vote") == baseline_row.get("predicted_vote"):
        return None
    best = None
    for segment in segment_keys(baseline_row, feature_map):
        stats = segment_stats.get(segment)
        if not stats:
            continue
        net = stats["benefit"] - stats["harm"]
        precision = stats["benefit"] / stats["support"] if stats["support"] else 0.0
        if stats["support"] < min_support or net < min_net_gain or precision < min_precision:
            continue
        score = (net, precision, stats["benefit"], -stats["harm"], stats["support"])
        if best is None or score > best[0]:
            best = (score, segment, dict(stats))
    if best is None:
        return None
    return {"segment": best[1], "stats": best[2]}


def clone_row(baseline_row: dict, oral_row: dict | None, selected: dict | None) -> dict:
    source = oral_row if selected and oral_row else baseline_row
    row = dict(source)
    row["model"] = "guarded_oral_argument_selector"
    row["correct"] = row.get("predicted_vote") == row.get("actual_vote")
    row["guarded_oral_argument_selector"] = {
        "selected": selected,
        "used_baseline": selected is None,
    }
    row["response"] = "SIMULATED EDUCATIONAL OUTPUT: guarded oral-argument selector."
    return row


def run_selector(
    probe_root: Path,
    feature_map_path: Path,
    output_dir: Path,
    *,
    min_support: int,
    min_net_gain: int,
    min_precision: float,
) -> dict:
    fold_ids = sorted(
        [fold_id_from_prediction(path, BASELINE) for path in (probe_root / "predictions").glob(f"*_{BASELINE}.jsonl")],
        key=fold_year,
    )
    maps = load_prediction_maps(probe_root, fold_ids)
    feature_map = read_feature_map(feature_map_path)
    results = []
    for fold_id in fold_ids:
        segment_stats = build_segment_stats(maps, prior_fold_ids(fold_id, fold_ids), feature_map)
        baseline_rows = maps[fold_id][BASELINE]
        oral_rows = maps[fold_id].get(CANDIDATE, {})
        rows = []
        switch_count = 0
        for key, baseline_row in sorted(baseline_rows.items()):
            oral_row = oral_rows.get(key)
            selected = choose_oral(
                baseline_row,
                oral_row,
                segment_stats,
                feature_map,
                min_support=min_support,
                min_net_gain=min_net_gain,
                min_precision=min_precision,
            )
            if selected:
                switch_count += 1
            rows.append(clone_row(baseline_row, oral_row, selected))
        prediction_out = output_dir / "predictions" / f"{fold_id}_guarded_oral_argument_selector.jsonl"
        score_out = output_dir / "scores" / f"{fold_id}_guarded_oral_argument_selector.json"
        write_jsonl(prediction_out, rows)
        score = score_predictions(rows)
        score_out.parent.mkdir(parents=True, exist_ok=True)
        score_out.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
        results.append(
            {
                "correct": score["overall"]["correct"],
                "fold_id": fold_id,
                "switch_count": switch_count,
                "total": score["overall"]["total"],
            }
        )
    return summarize(results, maps, fold_ids)


def summarize(results: list[dict], maps: dict[str, dict[str, dict]], fold_ids: list[str]) -> dict:
    baseline_correct = 0
    oral_correct = 0
    selector_correct = 0
    total = 0
    folds = {}
    for result in results:
        fold_id = result["fold_id"]
        baseline_score = score_predictions(list(maps[fold_id][BASELINE].values()))["overall"]
        oral_score = score_predictions(list(maps[fold_id][CANDIDATE].values()))["overall"]
        baseline_correct += baseline_score["correct"]
        oral_correct += oral_score["correct"]
        selector_correct += result["correct"]
        total += result["total"]
        folds[fold_id] = {
            "baseline_correct": baseline_score["correct"],
            "oral_correct": oral_score["correct"],
            "selector_correct": result["correct"],
            "selector_delta_vs_baseline": result["correct"] - baseline_score["correct"],
            "selector_delta_vs_oral": result["correct"] - oral_score["correct"],
            "switch_count": result["switch_count"],
            "total": result["total"],
        }
    deltas = {fold_id: folds[fold_id]["selector_delta_vs_baseline"] for fold_id in fold_ids}
    return {
        "aggregate": {
            "behavioral_no_oral": {
                "accuracy": baseline_correct / total if total else None,
                "correct": baseline_correct,
                "total": total,
            },
            "oral_v1": {
                "accuracy": oral_correct / total if total else None,
                "correct": oral_correct,
                "delta_vs_baseline": oral_correct - baseline_correct,
                "total": total,
            },
            "guarded_oral_argument_selector": {
                "accuracy": selector_correct / total if total else None,
                "correct": selector_correct,
                "delta_vs_baseline": selector_correct - baseline_correct,
                "delta_vs_oral": selector_correct - oral_correct,
                "total": total,
            },
        },
        "fold_deltas_vs_baseline": deltas,
        "folds": folds,
        "promotion_guard": {
            "passed": selector_correct > baseline_correct and all(delta >= 0 for delta in deltas.values()),
            "rule": "selector must improve aggregate behavioral accuracy and avoid negative fold transfer",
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
            f"- `{fold_id}`: selector vs baseline {fold['selector_delta_vs_baseline']:+d}, "
            f"selector vs oral {fold['selector_delta_vs_oral']:+d}, switches {fold['switch_count']}"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run prior-fold guarded selector over oral argument v1 predictions.")
    parser.add_argument("--probe-root", type=Path, required=True)
    parser.add_argument("--case-features", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--title", default="Guarded Oral Argument Selector")
    parser.add_argument("--min-support", type=int, default=12)
    parser.add_argument("--min-net-gain", type=int, default=2)
    parser.add_argument("--min-precision", type=float, default=0.58)
    args = parser.parse_args()

    summary = run_selector(
        args.probe_root,
        args.case_features,
        args.output_dir,
        min_support=args.min_support,
        min_net_gain=args.min_net_gain,
        min_precision=args.min_precision,
    )
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary, args.title), encoding="utf-8")
    print(json.dumps({"summary": str(args.summary_output), "markdown": str(args.markdown_output)}, indent=2))


if __name__ == "__main__":
    main()
