#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl


VOTES = ("first_party", "second_party")
NULL_MODEL = "always_first_party"
DEFAULT_CANDIDATES = [
    "always_second_party",
    "global_prior",
    "justice_prior",
    "behavioral_interactions",
    "behavioral_scdb_strict",
    "structured_lower_only",
    "structured_no_case_features",
    "structured_case_global_only",
    "structured_justice_lower_only",
    "calibrated_pockets",
    "second_party_pockets",
    "guarded_selector",
]


def fold_year(fold_id: str) -> int:
    return int(fold_id.removeprefix("rolling_year_"))


def candidate_path(prediction_root: Path, fold_id: str, candidate: str) -> Path:
    if candidate.startswith("structured_"):
        name = candidate.removeprefix("structured_")
        return prediction_root / "structured_sweep" / "predictions" / f"{fold_id}_{name}.jsonl"
    if candidate in {"calibrated_pockets", "second_party_pockets", "guarded_selector"}:
        return prediction_root / candidate / "predictions" / f"{fold_id}_{candidate}.jsonl"
    return prediction_root / "baselines" / "predictions" / f"{fold_id}_{candidate}.jsonl"


def load_prediction_maps(prediction_root: Path, fold_ids: list[str], candidates: list[str]) -> dict[str, dict[str, dict]]:
    loaded: dict[str, dict[str, dict]] = {}
    all_names = [NULL_MODEL, *candidates]
    for fold_id in fold_ids:
        fold_maps: dict[str, dict] = {}
        for candidate in all_names:
            path = candidate_path(prediction_root, fold_id, candidate)
            if not path.exists():
                continue
            fold_maps[candidate] = {
                (row["case_id"], row["justice_slug"]): row
                for row in read_jsonl(path)
            }
        loaded[fold_id] = fold_maps
    return loaded


def clone_with_vote(null_row: dict, vote: str, model: str, method_meta: dict) -> dict:
    row = dict(null_row)
    row["model"] = model
    row["predicted_vote"] = vote
    row["correct"] = vote == row.get("actual_vote")
    row["confidence"] = 0.5 if vote != null_row.get("predicted_vote") else null_row.get("confidence", 1.0)
    row["probability_first_party"] = 1.0 if vote == "first_party" else 0.0
    row["latest_accuracy_method"] = method_meta
    row["response"] = (
        "SIMULATED EDUCATIONAL OUTPUT: leakage-safe recent-method selector. "
        f"Predicted {vote}."
    )
    return row


def segment_keys(row: dict) -> list[str]:
    keys = [f"justice={row.get('justice_slug', '')}", f"cohort={row.get('cohort', '')}"]
    for tag in row.get("issue_tags", []) or []:
        keys.append(f"issue={str(tag).strip().lower()}")
        keys.append(f"justice_issue={row.get('justice_slug', '')}|{str(tag).strip().lower()}")
    return [key for key in keys if not key.endswith("=") and "|None" not in key]


def prior_fold_ids(fold_id: str, fold_ids: list[str]) -> list[str]:
    year = fold_year(fold_id)
    return [candidate for candidate in fold_ids if fold_year(candidate) < year]


def score_candidate_history(
    maps: dict[str, dict[str, dict]],
    prior_ids: list[str],
    candidates: list[str],
) -> dict[str, dict[str, int]]:
    stats = {candidate: {"correct": 0, "total": 0} for candidate in candidates}
    for prior_id in prior_ids:
        null_rows = maps.get(prior_id, {}).get(NULL_MODEL, {})
        for candidate in candidates:
            rows = maps.get(prior_id, {}).get(candidate, {})
            for key, null_row in null_rows.items():
                row = rows.get(key)
                if not row:
                    continue
                stats[candidate]["correct"] += int(row.get("correct") is True)
                stats[candidate]["total"] += 1
    return stats


def candidate_accuracy(stats: dict[str, int]) -> float:
    return stats["correct"] / stats["total"] if stats["total"] else 0.0


def history_segment_stats(
    maps: dict[str, dict[str, dict]],
    prior_ids: list[str],
    candidates: list[str],
) -> dict[str, dict[str, dict[str, int]]]:
    stats: dict[str, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(lambda: {"benefit": 0, "harm": 0, "support": 0}))
    for prior_id in prior_ids:
        null_rows = maps.get(prior_id, {}).get(NULL_MODEL, {})
        for key, null_row in null_rows.items():
            for segment in segment_keys(null_row):
                for candidate in candidates:
                    row = maps.get(prior_id, {}).get(candidate, {}).get(key)
                    if not row:
                        continue
                    bucket = stats[segment][candidate]
                    if row.get("predicted_vote") == null_row.get("predicted_vote"):
                        continue
                    bucket["support"] += 1
                    if row.get("correct") and not null_row.get("correct"):
                        bucket["benefit"] += 1
                    elif null_row.get("correct") and not row.get("correct"):
                        bucket["harm"] += 1
    return stats


def actual_segment_rates(maps: dict[str, dict[str, dict]], prior_ids: list[str]) -> dict[str, dict[str, int]]:
    rates: dict[str, dict[str, int]] = defaultdict(lambda: {"first_party": 0, "second_party": 0, "total": 0})
    for prior_id in prior_ids:
        for row in maps.get(prior_id, {}).get(NULL_MODEL, {}).values():
            vote = row.get("actual_vote")
            if vote not in VOTES:
                continue
            for segment in segment_keys(row):
                rates[segment][vote] += 1
                rates[segment]["total"] += 1
    return rates


def method_portfolio_vote(row_maps: dict[str, dict], key: tuple[str, str], candidates: list[str]) -> tuple[str, dict]:
    counts: Counter[str] = Counter()
    voters = []
    for candidate in candidates:
        row = row_maps.get(candidate, {}).get(key)
        if row and row.get("predicted_vote") in VOTES:
            counts[row["predicted_vote"]] += 1
            voters.append(candidate)
    if counts["second_party"] > counts["first_party"]:
        return "second_party", {"vote_counts": dict(counts), "voters": voters}
    return "first_party", {"vote_counts": dict(counts), "voters": voters}


def method_weighted_vote(
    row_maps: dict[str, dict],
    key: tuple[str, str],
    candidates: list[str],
    history: dict[str, dict[str, int]],
) -> tuple[str, dict]:
    weights = {vote: 0.0 for vote in VOTES}
    used = {}
    for candidate in candidates:
        row = row_maps.get(candidate, {}).get(key)
        if not row or row.get("predicted_vote") not in VOTES:
            continue
        accuracy = candidate_accuracy(history.get(candidate, {"correct": 0, "total": 0}))
        weight = max(0.0, accuracy - 0.5)
        weights[row["predicted_vote"]] += weight
        used[candidate] = weight
    if weights["second_party"] > weights["first_party"]:
        return "second_party", {"weights": weights, "candidate_weights": used}
    return "first_party", {"weights": weights, "candidate_weights": used}


def method_local_selector(
    null_row: dict,
    row_maps: dict[str, dict],
    key: tuple[str, str],
    segment_history: dict[str, dict[str, dict[str, int]]],
    *,
    min_support: int,
    min_net_gain: int,
) -> tuple[str, dict]:
    best = None
    for segment in segment_keys(null_row):
        for candidate, stats in segment_history.get(segment, {}).items():
            net = stats["benefit"] - stats["harm"]
            if stats["support"] < min_support or net < min_net_gain:
                continue
            row = row_maps.get(candidate, {}).get(key)
            if not row or row.get("predicted_vote") == null_row.get("predicted_vote"):
                continue
            score = (net, stats["benefit"], -stats["harm"], stats["support"])
            if best is None or score > best[0]:
                best = (score, row["predicted_vote"], segment, candidate, dict(stats))
    if best is None:
        return null_row["predicted_vote"], {"selected": None}
    return best[1], {"selected": {"candidate": best[3], "segment": best[2], "stats": best[4]}}


def method_multicalibrated_override(
    null_row: dict,
    row_maps: dict[str, dict],
    key: tuple[str, str],
    segment_rates: dict[str, dict[str, int]],
    segment_history: dict[str, dict[str, dict[str, int]]],
    *,
    min_support: int,
) -> tuple[str, dict]:
    best = None
    for segment in segment_keys(null_row):
        rate = segment_rates.get(segment, {})
        total = rate.get("total", 0)
        if total < min_support:
            continue
        second_rate = rate.get("second_party", 0) / total
        if second_rate < 0.52:
            continue
        for candidate, stats in segment_history.get(segment, {}).items():
            row = row_maps.get(candidate, {}).get(key)
            if not row or row.get("predicted_vote") != "second_party":
                continue
            net = stats["benefit"] - stats["harm"]
            if stats["support"] < 5 or net <= 0:
                continue
            score = (second_rate, net, stats["benefit"], stats["support"])
            if best is None or score > best[0]:
                best = (score, segment, candidate, dict(stats), dict(rate))
    if best is None:
        return null_row["predicted_vote"], {"selected": None}
    return "second_party", {"selected": {"segment": best[1], "candidate": best[2], "stats": best[3], "rate": best[4]}}


def method_conservative_agreement(
    null_row: dict,
    row_maps: dict[str, dict],
    key: tuple[str, str],
    candidates: list[str],
    history: dict[str, dict[str, int]],
    *,
    min_models: int,
) -> tuple[str, dict]:
    eligible = [
        candidate
        for candidate in candidates
        if candidate_accuracy(history.get(candidate, {"correct": 0, "total": 0})) >= 0.60
    ]
    second_party = [
        candidate
        for candidate in eligible
        if row_maps.get(candidate, {}).get(key, {}).get("predicted_vote") == "second_party"
    ]
    if len(second_party) >= min_models and len(second_party) == len(eligible):
        return "second_party", {"eligible": eligible, "agreeing": second_party}
    return null_row["predicted_vote"], {"eligible": eligible, "agreeing": second_party}


def run_methods(args: argparse.Namespace) -> dict:
    fold_ids = sorted(
        [path.name.removesuffix("_test.jsonl") for path in args.fold_dir.glob("rolling_year_*_test.jsonl")],
        key=fold_year,
    )
    candidates = args.candidate or DEFAULT_CANDIDATES
    maps = load_prediction_maps(args.prediction_root, fold_ids, candidates)
    methods = {
        "tabarena_portfolio_vote": [],
        "prior_weighted_portfolio": [],
        "localized_model_selection": [],
        "multicalibrated_subgroup_override": [],
        "conservative_agreement_gate": [],
    }

    for fold_id in fold_ids:
        prior_ids = prior_fold_ids(fold_id, fold_ids)
        row_maps = maps[fold_id]
        null_rows = row_maps[NULL_MODEL]
        history = score_candidate_history(maps, prior_ids, candidates)
        segment_history = history_segment_stats(maps, prior_ids, candidates)
        segment_rates = actual_segment_rates(maps, prior_ids)
        for key, null_row in null_rows.items():
            vote, meta = method_portfolio_vote(row_maps, key, candidates)
            methods["tabarena_portfolio_vote"].append(
                clone_with_vote(null_row, vote, "latest_tabarena_portfolio_vote", {"fold_id": fold_id, **meta})
            )
            vote, meta = method_weighted_vote(row_maps, key, candidates, history)
            methods["prior_weighted_portfolio"].append(
                clone_with_vote(null_row, vote, "latest_prior_weighted_portfolio", {"fold_id": fold_id, **meta})
            )
            vote, meta = method_local_selector(
                null_row,
                row_maps,
                key,
                segment_history,
                min_support=args.local_min_support,
                min_net_gain=args.local_min_net_gain,
            )
            methods["localized_model_selection"].append(
                clone_with_vote(null_row, vote, "latest_localized_model_selection", {"fold_id": fold_id, **meta})
            )
            vote, meta = method_multicalibrated_override(
                null_row,
                row_maps,
                key,
                segment_rates,
                segment_history,
                min_support=args.multicalibration_min_support,
            )
            methods["multicalibrated_subgroup_override"].append(
                clone_with_vote(null_row, vote, "latest_multicalibrated_subgroup_override", {"fold_id": fold_id, **meta})
            )
            vote, meta = method_conservative_agreement(
                null_row,
                row_maps,
                key,
                candidates,
                history,
                min_models=args.agreement_min_models,
            )
            methods["conservative_agreement_gate"].append(
                clone_with_vote(null_row, vote, "latest_conservative_agreement_gate", {"fold_id": fold_id, **meta})
            )

    baseline_summary = json.loads(args.baseline_summary.read_text(encoding="utf-8"))
    always_first = baseline_summary["aggregate"][NULL_MODEL]
    summary = {
        "always_first": always_first,
        "methods": {},
        "promotion_guard": {
            "null_model": NULL_MODEL,
            "rule": "candidate must beat always_first_party by at least one vote on every V3 rolling fold",
        },
        "source_mapping": {
            "tabarena_portfolio_vote": "TabArena-style model portfolio voting",
            "prior_weighted_portfolio": "recent ensemble weighting with prior fold performance",
            "localized_model_selection": "localized conformal/model-selection inspired segment routing",
            "multicalibrated_subgroup_override": "multicalibration-inspired subgroup correction",
            "conservative_agreement_gate": "high-precision agreement gate over historically credible models",
        },
    }
    always_by_fold = {
        fold_id: fold_scores[NULL_MODEL]["correct"]
        for fold_id, fold_scores in baseline_summary["folds"].items()
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for method, rows in methods.items():
        prediction_path = args.output_dir / f"{method}.jsonl"
        score_path = args.output_dir / f"{method}_score.json"
        write_jsonl(prediction_path, rows)
        score = score_predictions(rows)
        score_path.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
        by_fold = {}
        for row in rows:
            by_fold.setdefault(row["latest_accuracy_method"]["fold_id"], {"correct": 0, "total": 0})
            by_fold[row["latest_accuracy_method"]["fold_id"]]["correct"] += int(row["correct"] is True)
            by_fold[row["latest_accuracy_method"]["fold_id"]]["total"] += 1
        fold_deltas = {
            fold_id: fold_score["correct"] - always_by_fold[fold_id]
            for fold_id, fold_score in sorted(by_fold.items())
        }
        summary["methods"][method] = {
            "accuracy": score["overall"]["accuracy"],
            "correct": score["overall"]["correct"],
            "delta_vs_always_first": score["overall"]["correct"] - always_first["correct"],
            "fold_deltas_vs_always_first": fold_deltas,
            "promotion_guard_passed": all(delta > 0 for delta in fold_deltas.values()),
            "predictions": str(prediction_path),
            "score": str(score_path),
            "total": score["overall"]["total"],
        }
    return summary


def render_markdown(summary: dict) -> str:
    null = summary["always_first"]
    lines = [
        "# Latest Accuracy Methods V1",
        "",
        "Recent-method-inspired, leakage-safe selectors over a rolling vote-side benchmark.",
        "Each method uses prior rolling folds only for model choice, calibration, or gating.",
        "",
        f"- Always-first reference: {null['correct']}/{null['total']} ({null['accuracy']:.2%})",
        "",
        "## Results",
        "",
    ]
    for method, result in sorted(summary["methods"].items()):
        lines.append(
            f"- `{method}`: {result['correct']}/{result['total']} ({result['accuracy']:.2%}), "
            f"delta {result['delta_vs_always_first']:+d}, guard {result['promotion_guard_passed']}"
        )
    lines.extend(["", "## Mapping", ""])
    for method, mapping in sorted(summary["source_mapping"].items()):
        lines.append(f"- `{method}`: {mapping}.")
    lines.extend(["", "## Decision", "", "No method should be promoted unless it beats always-first on every rolling fold."])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run recent-method-inspired selectors on Rolling Benchmark V3.")
    parser.add_argument("--fold-dir", type=Path, required=True)
    parser.add_argument("--prediction-root", type=Path, required=True)
    parser.add_argument("--baseline-summary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--candidate", action="append", default=[])
    parser.add_argument("--local-min-support", type=int, default=10)
    parser.add_argument("--local-min-net-gain", type=int, default=3)
    parser.add_argument("--multicalibration-min-support", type=int, default=20)
    parser.add_argument("--agreement-min-models", type=int, default=2)
    args = parser.parse_args()

    summary = run_methods(args)
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary), encoding="utf-8")
    print(json.dumps({"markdown": str(args.markdown_output), "summary": str(args.summary_output)}, indent=2))


if __name__ == "__main__":
    main()
