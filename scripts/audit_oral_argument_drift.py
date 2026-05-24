#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from scotus_sim.evaluation import read_jsonl
from scotus_sim.statistical_baselines import read_feature_map


MODEL_SUFFIX = {
    "no_oral": "behavioral_no_oral",
    "raw_oral_v1": "behavioral_with_oral_v1",
    "availability_volume": "behavioral_with_oral_v1",
    "questions_only": "behavioral_with_oral_v1",
}


def fold_year(fold_id: str) -> int:
    return int(fold_id.removeprefix("rolling_year_"))


def fold_id_from_prediction(path: Path, suffix: str) -> str:
    return path.name.removesuffix(f"_{suffix}.jsonl")


def prediction_path(root: Path, fold_id: str, suffix: str) -> Path:
    return root / "predictions" / f"{fold_id}_{suffix}.jsonl"


def load_candidate_maps(candidate_roots: dict[str, Path]) -> tuple[list[str], dict[str, dict[str, dict[tuple[str, str], dict]]]]:
    baseline_root = candidate_roots["no_oral"]
    fold_ids = sorted(
        [
            fold_id_from_prediction(path, MODEL_SUFFIX["no_oral"])
            for path in (baseline_root / "predictions").glob(f"*_{MODEL_SUFFIX['no_oral']}.jsonl")
        ],
        key=fold_year,
    )
    maps: dict[str, dict[str, dict[tuple[str, str], dict]]] = {fold_id: {} for fold_id in fold_ids}
    for fold_id in fold_ids:
        for name, root in candidate_roots.items():
            path = prediction_path(root, fold_id, MODEL_SUFFIX[name])
            maps[fold_id][name] = {
                (row["case_id"], row["justice_slug"]): row
                for row in read_jsonl(path)
            }
    return fold_ids, maps


def normalized(counter: Counter[str]) -> dict[str, float]:
    total = sum(counter.values())
    if not total:
        return {}
    return {key: value / total for key, value in sorted(counter.items())}


def distribution_distance(left: dict[str, float], right: dict[str, float]) -> float:
    keys = set(left) | set(right)
    return sum(abs(left.get(key, 0.0) - right.get(key, 0.0)) for key in keys) / 2


def top_distribution_gaps(left: dict[str, float], right: dict[str, float], limit: int) -> list[dict]:
    keys = set(left) | set(right)
    rows = [
        {
            "key": key,
            "left": left.get(key, 0.0),
            "right": right.get(key, 0.0),
            "delta_left_minus_right": left.get(key, 0.0) - right.get(key, 0.0),
        }
        for key in keys
    ]
    return sorted(rows, key=lambda row: abs(row["delta_left_minus_right"]), reverse=True)[:limit]


def feature_tokens(case_id: str, feature_map: dict[str, dict]) -> list[str]:
    features = feature_map.get(case_id, {})
    tokens = []
    for key, value in sorted(features.items()):
        if key.startswith("oral_argument_"):
            tokens.append(f"{key}={str(value).strip().lower()}")
    return tokens


def fold_distribution(rows: list[dict], feature_map: dict[str, dict]) -> dict[str, dict[str, float]]:
    justice_counter = Counter(row.get("justice_slug", "") for row in rows)
    issue_counter: Counter[str] = Counter()
    oral_counter: Counter[str] = Counter()
    case_ids = set()
    for row in rows:
        for tag in row.get("issue_tags", []) or []:
            issue_counter[str(tag).strip().lower()] += 1
        if row.get("case_id") not in case_ids:
            case_ids.add(row.get("case_id"))
            oral_counter.update(feature_tokens(row.get("case_id", ""), feature_map))
    return {
        "issue_tags": normalized(issue_counter),
        "justice": normalized(justice_counter),
        "oral_features": normalized(oral_counter),
    }


def correct_count(rows: dict[tuple[str, str], dict]) -> int:
    return sum(1 for row in rows.values() if row.get("correct"))


def changed_keys(baseline: dict[tuple[str, str], dict], candidate: dict[tuple[str, str], dict]) -> set[tuple[str, str]]:
    changed = set()
    for key, baseline_row in baseline.items():
        candidate_row = candidate.get(key)
        if candidate_row and candidate_row.get("predicted_vote") != baseline_row.get("predicted_vote"):
            changed.add(key)
    return changed


def jaccard(left: set, right: set) -> float:
    if not left and not right:
        return 1.0
    return len(left & right) / len(left | right)


def audit(candidate_roots: dict[str, Path], feature_map_path: Path, *, top_limit: int) -> dict:
    fold_ids, maps = load_candidate_maps(candidate_roots)
    feature_map = read_feature_map(feature_map_path)
    folds = {}
    distributions = {}
    for fold_id in fold_ids:
        baseline = maps[fold_id]["no_oral"]
        total = len(baseline)
        base_correct = correct_count(baseline)
        raw_changed = changed_keys(baseline, maps[fold_id]["raw_oral_v1"])
        availability_changed = changed_keys(baseline, maps[fold_id]["availability_volume"])
        questions_changed = changed_keys(baseline, maps[fold_id]["questions_only"])
        fold_rows = list(baseline.values())
        distributions[fold_id] = fold_distribution(fold_rows, feature_map)
        folds[fold_id] = {
            "candidate_deltas_vs_baseline": {
                name: correct_count(rows) - base_correct
                for name, rows in maps[fold_id].items()
                if name != "no_oral"
            },
            "changed_vote_rates": {
                "raw_oral_v1": len(raw_changed) / total if total else 0.0,
                "availability_volume": len(availability_changed) / total if total else 0.0,
                "questions_only": len(questions_changed) / total if total else 0.0,
            },
            "changed_vote_overlap": {
                "availability_vs_raw_jaccard": jaccard(availability_changed, raw_changed),
                "questions_vs_raw_jaccard": jaccard(questions_changed, raw_changed),
                "availability_vs_questions_jaccard": jaccard(availability_changed, questions_changed),
            },
            "no_oral_correct": base_correct,
            "total": total,
        }
    positive_folds = [
        fold_id
        for fold_id, row in folds.items()
        if row["candidate_deltas_vs_baseline"]["raw_oral_v1"] > 0
    ]
    negative_folds = [
        fold_id
        for fold_id, row in folds.items()
        if row["candidate_deltas_vs_baseline"]["raw_oral_v1"] < 0
    ]
    drift = compare_fold_groups(distributions, negative_folds, positive_folds, top_limit=top_limit)
    return {
        "folds": folds,
        "negative_raw_oral_folds": negative_folds,
        "positive_raw_oral_folds": positive_folds,
        "group_drift_negative_vs_positive": drift,
    }


def average_distributions(distributions: dict[str, dict], fold_ids: list[str]) -> dict[str, dict[str, float]]:
    averaged = {}
    for family in ["issue_tags", "justice", "oral_features"]:
        counter: Counter[str] = Counter()
        for fold_id in fold_ids:
            for key, value in distributions[fold_id][family].items():
                counter[key] += value
        divisor = len(fold_ids) or 1
        averaged[family] = {key: value / divisor for key, value in sorted(counter.items())}
    return averaged


def compare_fold_groups(
    distributions: dict[str, dict],
    negative_folds: list[str],
    positive_folds: list[str],
    *,
    top_limit: int,
) -> dict:
    negative = average_distributions(distributions, negative_folds)
    positive = average_distributions(distributions, positive_folds)
    return {
        family: {
            "distance": distribution_distance(negative[family], positive[family]),
            "top_gaps": top_distribution_gaps(negative[family], positive[family], top_limit),
        }
        for family in ["issue_tags", "justice", "oral_features"]
    }


def render_markdown(summary: dict, title: str) -> str:
    lines = [f"# {title}", "", "## Fold Diagnostics", ""]
    for fold_id, row in sorted(summary["folds"].items()):
        lines.append(
            f"- `{fold_id}`: raw {row['candidate_deltas_vs_baseline']['raw_oral_v1']:+d}, "
            f"availability {row['candidate_deltas_vs_baseline']['availability_volume']:+d}, "
            f"questions {row['candidate_deltas_vs_baseline']['questions_only']:+d}, "
            f"raw changed {row['changed_vote_rates']['raw_oral_v1']:.1%}, "
            f"question/raw overlap {row['changed_vote_overlap']['questions_vs_raw_jaccard']:.2f}"
        )
    lines.extend(
        [
            "",
            f"- Negative raw oral folds: {', '.join(summary['negative_raw_oral_folds']) or 'none'}",
            f"- Positive raw oral folds: {', '.join(summary['positive_raw_oral_folds']) or 'none'}",
            "",
            "## Negative-Versus-Positive Drift",
            "",
        ]
    )
    for family, row in summary["group_drift_negative_vs_positive"].items():
        lines.append(f"### {family}")
        lines.append("")
        lines.append(f"- Distance: {row['distance']:.3f}")
        for gap in row["top_gaps"]:
            lines.append(
                f"- `{gap['key']}`: negative {gap['left']:.2%}, "
                f"positive {gap['right']:.2%}, delta {gap['delta_left_minus_right']:+.2%}"
            )
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit oral-argument feature drift across rolling folds.")
    parser.add_argument("--raw-oral-root", type=Path, required=True)
    parser.add_argument("--availability-root", type=Path, required=True)
    parser.add_argument("--questions-root", type=Path, required=True)
    parser.add_argument("--case-features", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--title", default="Oral Argument Drift Audit")
    parser.add_argument("--top-limit", type=int, default=8)
    args = parser.parse_args()

    candidate_roots = {
        "no_oral": args.raw_oral_root,
        "raw_oral_v1": args.raw_oral_root,
        "availability_volume": args.availability_root,
        "questions_only": args.questions_root,
    }
    summary = audit(candidate_roots, args.case_features, top_limit=args.top_limit)
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary, args.title), encoding="utf-8")
    print(json.dumps({"summary": str(args.summary_output), "markdown": str(args.markdown_output)}, indent=2))


if __name__ == "__main__":
    main()
