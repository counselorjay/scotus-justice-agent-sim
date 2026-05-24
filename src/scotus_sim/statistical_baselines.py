from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from scotus_sim.evaluation import (
    compare_prediction_runs,
    hydrate_prediction_rows,
    read_jsonl,
    score_predictions,
    write_jsonl,
)
from scotus_sim.justice_dates import cohort_label, parse_date, years_on_court
from scotus_sim.profiles import get_profiles

Vote = str


@dataclass(frozen=True)
class PriorEstimate:
    name: str
    probability_first_party: float
    support: int
    weight: float


def _actual_votes(case: dict) -> dict[str, Vote]:
    votes = case.get("actual_votes", {})
    return votes if isinstance(votes, dict) else {}


def _valid_vote(vote: object) -> bool:
    return vote in {"first_party", "second_party"}


def _outcome_to_probability(vote: Vote) -> float:
    return 1.0 if vote == "first_party" else 0.0


def _smooth(first_party_count: float, total: float, alpha: float = 1.0) -> float:
    return (first_party_count + alpha) / (total + (2 * alpha)) if total else 0.5


def _case_date(case: dict):
    return parse_date(case.get("decision_date", ""))


def training_rows_before(cases: list[dict], target_case: dict) -> list[dict]:
    target_date = _case_date(target_case)
    if target_date is None:
        return []
    rows = []
    for case in cases:
        case_date = _case_date(case)
        if case_date is not None and case_date < target_date:
            rows.append(case)
    return rows


def _feature_counts(cases: list[dict], case_feature_keys: set[str] | None = None) -> dict[tuple[str, str, str], list[float]]:
    counts: dict[tuple[str, str, str], list[float]] = defaultdict(lambda: [0.0, 0.0])
    for case in cases:
        issue_tags = [str(tag).lower() for tag in case.get("issue_tags", [])]
        lower_court = str(case.get("lower_court_history", "")).lower()
        for justice_slug, vote in _actual_votes(case).items():
            if not _valid_vote(vote):
                continue
            outcome = _outcome_to_probability(vote)
            feature_values = [
                ("global", "all", "all"),
                ("justice", justice_slug, "all"),
                ("case_outcome", "all", "all"),
            ]
            if _valid_vote(case.get("actual_outcome")):
                feature_values.append(("actual_outcome_prior", "all", str(case["actual_outcome"])))
            for tag in issue_tags:
                feature_values.append(("issue", tag, "all"))
                feature_values.append(("justice_issue", justice_slug, tag))
            if lower_court:
                feature_values.append(("lower_court", lower_court, "all"))
                feature_values.append(("justice_lower_court", justice_slug, lower_court))
            for feature in case_characterization_feature_values(
                case,
                include_keys=case_feature_keys,
                justice_slug=justice_slug,
            ):
                feature_values.append(("case_feature", feature, "all"))
                feature_values.append(("justice_case_feature", justice_slug, feature))
            for feature in feature_values:
                counts[feature][0] += outcome
                counts[feature][1] += 1.0
    return counts


def case_characterization_feature_values(
    case: dict,
    include_keys: set[str] | None = None,
    justice_slug: str | None = None,
) -> list[str]:
    raw_features = case.get("case_features") or case.get("features") or {}
    if not isinstance(raw_features, dict):
        return []
    values = []
    feature_items = [(key, value) for key, value in raw_features.items() if key != "_justice_features"]
    justice_features = raw_features.get("_justice_features", {})
    if justice_slug and isinstance(justice_features, dict):
        for key, value in dict(justice_features.get(justice_slug, {})).items():
            feature_items.append((f"justice_lens_{key}", value))
    for key, raw_value in sorted(feature_items):
        if include_keys is not None and key not in include_keys:
            continue
        if key in {"primary_doctrine", "decision_axis"}:
            continue
        if isinstance(raw_value, list):
            items = raw_value
        else:
            items = [raw_value]
        for item in items:
            text = str(item).strip().lower().replace(" ", "_")
            if text and text != "unclear":
                values.append(f"{key}={text}")
    return values


def _estimate(counts: dict[tuple[str, str, str], list[float]], key: tuple[str, str, str], weight: float) -> PriorEstimate | None:
    first_party_count, total = counts.get(key, [0.0, 0.0])
    if not total:
        return None
    return PriorEstimate(key[0], _smooth(first_party_count, total), int(total), weight)


def _logit(probability: float) -> float:
    clipped = min(max(probability, 0.001), 0.999)
    return math.log(clipped / (1.0 - clipped))


def combine_estimates(estimates: list[PriorEstimate]) -> float:
    if not estimates:
        return 0.5
    weighted_logit = sum(_logit(item.probability_first_party) * item.weight for item in estimates)
    total_weight = sum(item.weight for item in estimates)
    return 1.0 / (1.0 + math.exp(-(weighted_logit / total_weight)))


def behavioral_probability(
    case: dict,
    justice_slug: str,
    training_cases: list[dict],
    case_feature_keys: set[str] | None = None,
    case_feature_weight: float = 0.7,
    justice_case_feature_weight: float = 1.2,
) -> tuple[float, list[PriorEstimate]]:
    counts = _feature_counts(training_cases, case_feature_keys=case_feature_keys)
    issue_tags = [str(tag).lower() for tag in case.get("issue_tags", [])]
    lower_court = str(case.get("lower_court_history", "")).lower()
    estimates: list[PriorEstimate] = []
    for key, weight in [
        (("global", "all", "all"), 0.5),
        (("justice", justice_slug, "all"), 1.2),
    ]:
        estimate = _estimate(counts, key, weight)
        if estimate:
            estimates.append(estimate)
    for tag in issue_tags:
        for key, weight in [
            (("issue", tag, "all"), 0.8),
            (("justice_issue", justice_slug, tag), 1.8),
        ]:
            estimate = _estimate(counts, key, weight)
            if estimate:
                estimates.append(estimate)
    if lower_court:
        for key, weight in [
            (("lower_court", lower_court, "all"), 0.5),
            (("justice_lower_court", justice_slug, lower_court), 0.8),
        ]:
            estimate = _estimate(counts, key, weight)
            if estimate:
                estimates.append(estimate)
    for feature in case_characterization_feature_values(
        case,
        include_keys=case_feature_keys,
        justice_slug=justice_slug,
    ):
        for key, weight in [
            (("case_feature", feature, "all"), case_feature_weight),
            (("justice_case_feature", justice_slug, feature), justice_case_feature_weight),
        ]:
            if weight <= 0:
                continue
            estimate = _estimate(counts, key, weight)
            if estimate:
                estimates.append(estimate)
    return combine_estimates(estimates), estimates


def null_probability(strategy: str, justice_slug: str, training_cases: list[dict]) -> float:
    counts = _feature_counts(training_cases)
    if strategy == "always_first_party":
        return 1.0
    if strategy == "always_second_party":
        return 0.0
    if strategy == "global_prior":
        estimate = _estimate(counts, ("global", "all", "all"), 1.0)
        return estimate.probability_first_party if estimate else 0.5
    if strategy == "justice_prior":
        estimate = _estimate(counts, ("justice", justice_slug, "all"), 1.0)
        if estimate:
            return estimate.probability_first_party
        estimate = _estimate(counts, ("global", "all", "all"), 1.0)
        return estimate.probability_first_party if estimate else 0.5
    raise ValueError(f"Unknown null strategy: {strategy}")


def prediction_row(case: dict, justice_slug: str, probability: float, model_name: str, evidence: list[PriorEstimate]) -> dict:
    as_of = _case_date(case)
    actual_vote = _actual_votes(case).get(justice_slug, "unknown")
    predicted_vote = "first_party" if probability >= 0.5 else "second_party"
    confidence = max(probability, 1.0 - probability)
    return {
        "actual_vote": actual_vote,
        "case_id": case["case_id"],
        "case_name": case.get("case_name", ""),
        "cohort": cohort_label(justice_slug, as_of) if as_of is not None else "unknown",
        "confidence": confidence,
        "correct": predicted_vote == actual_vote,
        "decision_date": case.get("decision_date", ""),
        "issue_tags": case.get("issue_tags", []),
        "justice": get_profiles({justice_slug})[0].name,
        "justice_slug": justice_slug,
        "model": model_name,
        "predicted_vote": predicted_vote,
        "probability_first_party": probability,
        "response": (
            "SIMULATED EDUCATIONAL OUTPUT: statistical pre-decision baseline. "
            f"Predicted {predicted_vote} with probability_first_party={probability:.3f}."
        ),
        "retrieved_count": 0,
        "retrieved_sources": [],
        "statistical_features": [
            {
                "name": item.name,
                "probability_first_party": item.probability_first_party,
                "support": item.support,
                "weight": item.weight,
            }
            for item in evidence
        ],
        "years_on_court": years_on_court(justice_slug, as_of) if as_of is not None else None,
    }


def run_temporal_baseline(args: argparse.Namespace) -> list[dict]:
    feature_map = read_feature_map(args.case_features)
    target_cases = apply_case_features(read_jsonl(args.cases), feature_map)
    training_cases = []
    for path in args.training_cases:
        training_cases.extend(apply_case_features(read_jsonl(path), feature_map))
    profiles = get_profiles()
    rows = []
    for case in target_cases:
        temporal_training = training_rows_before(training_cases, case)
        participating = set(case.get("participating_justices") or [])
        for profile in profiles:
            if participating and profile.slug not in participating:
                continue
            if args.strategy == "behavioral_interactions":
                probability, evidence = behavioral_probability(
                    case,
                    profile.slug,
                    temporal_training,
                    case_feature_keys=case_feature_keys_from_args(args),
                    case_feature_weight=args.case_feature_weight,
                    justice_case_feature_weight=args.justice_case_feature_weight,
                )
            else:
                probability = null_probability(args.strategy, profile.slug, temporal_training)
                evidence = []
            rows.append(prediction_row(case, profile.slug, probability, args.strategy, evidence))
    write_jsonl(args.output, rows)
    return rows


def read_feature_map(path: Path | None) -> dict[str, dict]:
    if path is None:
        return {}
    return {row["case_id"]: row.get("features", {}) for row in read_jsonl(path)}


def apply_case_features(cases: list[dict], feature_map: dict[str, dict]) -> list[dict]:
    if not feature_map:
        return cases
    enriched = []
    for case in cases:
        row = dict(case)
        if case.get("case_id") in feature_map:
            row["case_features"] = feature_map[case["case_id"]]
        enriched.append(row)
    return enriched


def case_feature_keys_from_args(args: argparse.Namespace) -> set[str] | None:
    raw_keys = getattr(args, "case_feature_key", None)
    if not raw_keys:
        return None
    return {key.strip() for key in raw_keys if key.strip()}


def run_ensemble(args: argparse.Namespace) -> list[dict]:
    llm_rows = {
        (row["case_id"], row["justice_slug"]): row
        for row in hydrate_prediction_rows(read_jsonl(args.llm_predictions), args.cases)
    }
    stat_rows = {
        (row["case_id"], row["justice_slug"]): row
        for row in hydrate_prediction_rows(read_jsonl(args.stat_predictions), args.cases)
    }
    rows = []
    for key in sorted(set(llm_rows) & set(stat_rows)):
        llm = llm_rows[key]
        stat = stat_rows[key]
        stat_confidence = float(stat.get("confidence") or 0.5)
        use_stat = stat_confidence >= args.stat_confidence_threshold
        predicted_vote = stat["predicted_vote"] if use_stat else llm["predicted_vote"]
        row = dict(llm)
        row.update(
            {
                "correct": predicted_vote == llm.get("actual_vote"),
                "ensemble_source": "statistical" if use_stat else "llm",
                "llm_predicted_vote": llm.get("predicted_vote"),
                "model": "llm_stat_confidence_gate",
                "predicted_vote": predicted_vote,
                "stat_confidence": stat_confidence,
                "stat_predicted_vote": stat.get("predicted_vote"),
                "stat_probability_first_party": stat.get("probability_first_party"),
            }
        )
        rows.append(row)
    write_jsonl(args.output, rows)
    return rows


def write_score(path: Path, rows: list[dict]) -> dict:
    score = score_predictions(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
    return score


def write_compare(path: Path, baseline: list[dict], candidate: list[dict]) -> dict:
    comparison = compare_prediction_runs(baseline, candidate)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(comparison, indent=2, sort_keys=True), encoding="utf-8")
    return comparison


def main() -> None:
    parser = argparse.ArgumentParser(description="Run temporal statistical SCOTUS vote baselines.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    baseline = subparsers.add_parser("baseline")
    baseline.add_argument("--cases", type=Path, required=True)
    baseline.add_argument("--training-cases", type=Path, action="append", required=True)
    baseline.add_argument("--output", type=Path, required=True)
    baseline.add_argument("--score-output", type=Path, required=True)
    baseline.add_argument(
        "--case-features",
        type=Path,
        default=None,
        help="Optional JSONL from scotus_sim.case_feature_extraction to add structured case features.",
    )
    baseline.add_argument(
        "--case-feature-key",
        action="append",
        default=[],
        help="Restrict structured case features to this feature key. May be repeated.",
    )
    baseline.add_argument("--case-feature-weight", type=float, default=0.7)
    baseline.add_argument("--justice-case-feature-weight", type=float, default=1.2)
    baseline.add_argument(
        "--strategy",
        choices=["always_first_party", "always_second_party", "global_prior", "justice_prior", "behavioral_interactions"],
        default="behavioral_interactions",
    )

    ensemble = subparsers.add_parser("ensemble")
    ensemble.add_argument("--cases", type=Path, required=True)
    ensemble.add_argument("--llm-predictions", type=Path, required=True)
    ensemble.add_argument("--stat-predictions", type=Path, required=True)
    ensemble.add_argument("--output", type=Path, required=True)
    ensemble.add_argument("--score-output", type=Path, required=True)
    ensemble.add_argument("--compare-output", type=Path, required=True)
    ensemble.add_argument("--stat-confidence-threshold", type=float, default=0.68)

    args = parser.parse_args()
    if args.command == "baseline":
        rows = run_temporal_baseline(args)
        score = write_score(args.score_output, rows)
        print(json.dumps({"predictions": str(args.output), "score": str(args.score_output), **score["overall"]}, indent=2))
    elif args.command == "ensemble":
        rows = run_ensemble(args)
        score = write_score(args.score_output, rows)
        comparison = write_compare(
            args.compare_output,
            hydrate_prediction_rows(read_jsonl(args.llm_predictions), args.cases),
            rows,
        )
        print(
            json.dumps(
                {
                    "predictions": str(args.output),
                    "score": str(args.score_output),
                    "compare": str(args.compare_output),
                    **score["overall"],
                    "improved_count": comparison["improved_count"],
                    "regressed_count": comparison["regressed_count"],
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
