#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl
from scotus_sim.statistical_baselines import read_feature_map


BASELINE = "no_oral"
MODEL_SUFFIX = {
    "no_oral": "behavioral_no_oral",
    "raw_oral_v1": "behavioral_with_oral_v1",
    "availability_volume": "behavioral_with_oral_v1",
    "questions_only": "behavioral_with_oral_v1",
}


def fold_year(fold_id: str) -> int:
    return int(fold_id.removeprefix("rolling_year_"))


def era_bucket(fold_id: str) -> str:
    year = fold_year(fold_id)
    if year <= 2015:
        return "early"
    if year <= 2020:
        return "middle"
    return "recent"


def fold_id_from_prediction(path: Path, suffix: str) -> str:
    return path.name.removesuffix(f"_{suffix}.jsonl")


def prediction_path(root: Path, fold_id: str, suffix: str) -> Path:
    return root / "predictions" / f"{fold_id}_{suffix}.jsonl"


def load_candidate_maps(candidate_roots: dict[str, Path]) -> tuple[list[str], dict[str, dict[str, dict[tuple[str, str], dict]]]]:
    baseline_root = candidate_roots[BASELINE]
    fold_ids = sorted(
        [
            fold_id_from_prediction(path, MODEL_SUFFIX[BASELINE])
            for path in (baseline_root / "predictions").glob(f"*_{MODEL_SUFFIX[BASELINE]}.jsonl")
        ],
        key=fold_year,
    )
    maps: dict[str, dict[str, dict[tuple[str, str], dict]]] = {fold_id: {} for fold_id in fold_ids}
    for fold_id in fold_ids:
        for name, root in candidate_roots.items():
            path = prediction_path(root, fold_id, MODEL_SUFFIX[name])
            if path.exists():
                maps[fold_id][name] = {
                    (row["case_id"], row["justice_slug"]): row
                    for row in read_jsonl(path)
                }
    return fold_ids, maps


def prior_fold_ids(fold_id: str, fold_ids: list[str], *, prior_window: int) -> list[str]:
    priors = [prior for prior in fold_ids if fold_year(prior) < fold_year(fold_id)]
    return priors[-prior_window:] if prior_window else priors


def probability(row: dict) -> float:
    return float(row.get("probability_first_party", 0.5))


def bucket(value: float, thresholds: tuple[float, float], labels: tuple[str, str, str]) -> str:
    if value < thresholds[0]:
        return labels[0]
    if value < thresholds[1]:
        return labels[1]
    return labels[2]


def confidence_bucket(row: dict) -> str:
    return bucket(abs(probability(row) - 0.5), (0.08, 0.18), ("low", "medium", "high"))


def move_bucket(baseline_row: dict, candidate_row: dict) -> str:
    return bucket(abs(probability(candidate_row) - probability(baseline_row)), (0.04, 0.12), ("weak", "medium", "strong"))


def clean_token(value: object) -> str:
    return str(value).strip().lower().replace(" ", "_")


def segment_keys(fold_id: str, baseline_row: dict, candidate_row: dict, feature_map: dict[str, dict]) -> list[str]:
    segments = [
        "global",
        f"era={era_bucket(fold_id)}",
        f"justice={baseline_row.get('justice_slug', '')}",
        f"candidate_move={move_bucket(baseline_row, candidate_row)}",
        f"baseline_confidence={confidence_bucket(baseline_row)}",
        f"margin_pair={confidence_bucket(baseline_row)}|{move_bucket(baseline_row, candidate_row)}",
    ]
    for tag in baseline_row.get("issue_tags", []) or []:
        tag_text = clean_token(tag)
        if tag_text:
            segments.append(f"issue={tag_text}")
            segments.append(f"issue_era={tag_text}|{era_bucket(fold_id)}")
            segments.append(f"justice_issue={baseline_row.get('justice_slug', '')}|{tag_text}")
    for key, value in sorted(feature_map.get(baseline_row.get("case_id"), {}).items()):
        if not key.startswith("oral_argument_"):
            continue
        value_text = clean_token(value)
        if value_text and value_text != "unclear":
            segments.append(f"oral={key}:{value_text}")
    return segments


def build_segment_stats(
    maps: dict[str, dict[str, dict[tuple[str, str], dict]]],
    fold_ids: list[str],
    candidate_names: list[str],
    feature_map: dict[str, dict],
) -> dict[tuple[str, str], dict[str, int]]:
    stats: dict[tuple[str, str], dict[str, int]] = defaultdict(lambda: {"benefit": 0, "harm": 0, "support": 0})
    for fold_id in fold_ids:
        baseline_rows = maps.get(fold_id, {}).get(BASELINE, {})
        for key, baseline_row in baseline_rows.items():
            for candidate in candidate_names:
                if candidate == BASELINE:
                    continue
                candidate_row = maps.get(fold_id, {}).get(candidate, {}).get(key)
                if not candidate_row or candidate_row.get("predicted_vote") == baseline_row.get("predicted_vote"):
                    continue
                for segment in segment_keys(fold_id, baseline_row, candidate_row, feature_map):
                    stat = stats[(candidate, segment)]
                    stat["support"] += 1
                    if candidate_row.get("correct") and not baseline_row.get("correct"):
                        stat["benefit"] += 1
                    elif baseline_row.get("correct") and not candidate_row.get("correct"):
                        stat["harm"] += 1
    return stats


def choose_candidate(
    fold_id: str,
    baseline_row: dict,
    candidate_rows: dict[str, dict],
    candidate_names: list[str],
    segment_stats: dict[tuple[str, str], dict[str, int]],
    feature_map: dict[str, dict],
    *,
    min_support: int,
    min_net_gain: int,
    min_precision: float,
) -> dict | None:
    best = None
    for candidate in candidate_names:
        if candidate == BASELINE:
            continue
        candidate_row = candidate_rows.get(candidate)
        if not candidate_row or candidate_row.get("predicted_vote") == baseline_row.get("predicted_vote"):
            continue
        for segment in segment_keys(fold_id, baseline_row, candidate_row, feature_map):
            stats = segment_stats.get((candidate, segment))
            if not stats:
                continue
            net = stats["benefit"] - stats["harm"]
            precision = stats["benefit"] / stats["support"] if stats["support"] else 0.0
            if stats["support"] < min_support or net < min_net_gain or precision < min_precision:
                continue
            score = (net, precision, stats["benefit"], -stats["harm"], stats["support"], candidate)
            if best is None or score > best[0]:
                best = (score, candidate, segment, dict(stats))
    if best is None:
        return None
    return {"candidate": best[1], "segment": best[2], "stats": best[3]}


def clone_row(baseline_row: dict, candidate_rows: dict[str, dict], selected: dict | None) -> dict:
    candidate = selected["candidate"] if selected else BASELINE
    source = candidate_rows.get(candidate, baseline_row) if selected else baseline_row
    row = dict(source)
    row["model"] = "transfer_aware_oral_selector"
    row["correct"] = row.get("predicted_vote") == row.get("actual_vote")
    row["transfer_aware_oral_selector"] = {"selected": selected, "used_baseline": selected is None}
    row["response"] = "SIMULATED EDUCATIONAL OUTPUT: transfer-aware oral selector."
    return row


def correct_count(rows: dict[tuple[str, str], dict]) -> int:
    return sum(1 for row in rows.values() if row.get("correct"))


def run_selector(
    candidate_roots: dict[str, Path],
    feature_map_path: Path,
    output_dir: Path,
    *,
    prior_window: int,
    min_support: int,
    min_net_gain: int,
    min_precision: float,
) -> dict:
    fold_ids, maps = load_candidate_maps(candidate_roots)
    candidate_names = list(candidate_roots)
    feature_map = read_feature_map(feature_map_path)
    results = []
    for fold_id in fold_ids:
        segment_stats = build_segment_stats(
            maps,
            prior_fold_ids(fold_id, fold_ids, prior_window=prior_window),
            candidate_names,
            feature_map,
        )
        rows = []
        selection_counts = defaultdict(int)
        for key, baseline_row in sorted(maps[fold_id][BASELINE].items()):
            candidate_rows = {
                name: maps.get(fold_id, {}).get(name, {}).get(key)
                for name in candidate_names
                if name != BASELINE
            }
            selected = choose_candidate(
                fold_id,
                baseline_row,
                candidate_rows,
                candidate_names,
                segment_stats,
                feature_map,
                min_support=min_support,
                min_net_gain=min_net_gain,
                min_precision=min_precision,
            )
            selection_counts[selected["candidate"] if selected else BASELINE] += 1
            rows.append(clone_row(baseline_row, candidate_rows, selected))
        prediction_out = output_dir / "predictions" / f"{fold_id}_transfer_aware_oral_selector.jsonl"
        score_out = output_dir / "scores" / f"{fold_id}_transfer_aware_oral_selector.json"
        write_jsonl(prediction_out, rows)
        score = score_predictions(rows)
        score_out.parent.mkdir(parents=True, exist_ok=True)
        score_out.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
        results.append(
            {
                "correct": score["overall"]["correct"],
                "fold_id": fold_id,
                "selection_counts": dict(selection_counts),
                "total": score["overall"]["total"],
            }
        )
    return summarize(results, maps, candidate_names, fold_ids)


def score_candidate(maps: dict[str, dict[str, dict]], fold_id: str, candidate: str) -> dict:
    return score_predictions(list(maps[fold_id][candidate].values()))["overall"]


def summarize(
    results: list[dict],
    maps: dict[str, dict[str, dict]],
    candidate_names: list[str],
    fold_ids: list[str],
) -> dict:
    totals = {candidate: {"correct": 0, "total": 0} for candidate in candidate_names}
    selector_correct = 0
    total = 0
    folds = {}
    for result in results:
        fold_id = result["fold_id"]
        fold_scores = {}
        for candidate in candidate_names:
            score = score_candidate(maps, fold_id, candidate)
            totals[candidate]["correct"] += score["correct"]
            totals[candidate]["total"] += score["total"]
            fold_scores[candidate] = score["correct"]
        selector_correct += result["correct"]
        total += result["total"]
        folds[fold_id] = {
            "candidate_correct": fold_scores,
            "selector_correct": result["correct"],
            "selector_delta_vs_baseline": result["correct"] - fold_scores[BASELINE],
            "selection_counts": result["selection_counts"],
            "total": result["total"],
        }
    baseline_correct = totals[BASELINE]["correct"]
    candidate_summary = {
        name: {
            "accuracy": score["correct"] / score["total"] if score["total"] else None,
            "correct": score["correct"],
            "delta_vs_baseline": score["correct"] - baseline_correct,
            "total": score["total"],
        }
        for name, score in totals.items()
    }
    candidate_summary["transfer_aware_oral_selector"] = {
        "accuracy": selector_correct / total if total else None,
        "correct": selector_correct,
        "delta_vs_baseline": selector_correct - baseline_correct,
        "total": total,
    }
    deltas = {fold_id: folds[fold_id]["selector_delta_vs_baseline"] for fold_id in fold_ids}
    return {
        "aggregate": candidate_summary,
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
            f"selections {fold['selection_counts']}"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a transfer-aware selector over deterministic oral buckets.")
    parser.add_argument("--raw-oral-root", type=Path, required=True)
    parser.add_argument("--availability-root", type=Path, required=True)
    parser.add_argument("--questions-root", type=Path, required=True)
    parser.add_argument("--case-features", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--title", default="Transfer-Aware Oral Selector")
    parser.add_argument("--prior-window", type=int, default=3)
    parser.add_argument("--min-support", type=int, default=10)
    parser.add_argument("--min-net-gain", type=int, default=2)
    parser.add_argument("--min-precision", type=float, default=0.58)
    args = parser.parse_args()

    summary = run_selector(
        {
            BASELINE: args.raw_oral_root,
            "raw_oral_v1": args.raw_oral_root,
            "availability_volume": args.availability_root,
            "questions_only": args.questions_root,
        },
        args.case_features,
        args.output_dir,
        prior_window=args.prior_window,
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
