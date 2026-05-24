from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from pathlib import Path

from scotus_sim.evaluation import compare_prediction_runs, read_jsonl, score_predictions, write_jsonl
from scotus_sim.justice_dates import cohort_label, parse_date, years_on_court
from scotus_sim.profiles import get_profiles
from scotus_sim.statistical_baselines import (
    apply_case_features,
    case_characterization_feature_values,
    read_feature_map,
    training_rows_before,
)

VALID_VOTES = {"first_party", "second_party"}
NULL_SELECTION = "__null__"
DEFAULT_FEATURE_FAMILIES = {
    "case_feature",
    "issue",
    "justice",
    "justice_case_feature",
    "justice_issue",
    "justice_lower_court",
    "lower_court",
}
FEATURE_FAMILY_PRESETS: dict[str, tuple[set[str], bool]] = {
    "full": (DEFAULT_FEATURE_FAMILIES, False),
    "no_case_features": (DEFAULT_FEATURE_FAMILIES, True),
    "justice_only": ({"justice"}, False),
    "issue_only": ({"issue"}, False),
    "justice_issue_only": ({"justice", "issue", "justice_issue"}, False),
    "lower_only": ({"lower_court", "justice_lower_court"}, False),
    "justice_lower_only": ({"justice", "lower_court", "justice_lower_court"}, False),
    "case_global_only": ({"case_feature"}, False),
    "case_interaction_only": ({"justice_case_feature"}, False),
    "case_both_only": ({"case_feature", "justice_case_feature"}, False),
}
ADMIN_ISSUE_TAG_PREFIXES = ("unseen-",)
ADMIN_ISSUE_TAGS = {"holdout", "oyez-derived"}


def _actual_votes(case: dict) -> dict[str, str]:
    votes = case.get("actual_votes", {})
    return votes if isinstance(votes, dict) else {}


def _clean(value: object) -> str:
    return str(value or "").strip().lower().replace(" ", "_")


def _issue_tags(case: dict) -> list[str]:
    tags = []
    for raw_tag in case.get("issue_tags", []):
        tag = _clean(raw_tag)
        display_tag = str(raw_tag or "").strip().lower()
        if not tag:
            continue
        if display_tag in ADMIN_ISSUE_TAGS or display_tag.startswith(ADMIN_ISSUE_TAG_PREFIXES):
            continue
        tags.append(tag)
    return tags


def _sigmoid(value: float) -> float:
    if value < -35:
        return 0.0
    if value > 35:
        return 1.0
    return 1.0 / (1.0 + math.exp(-value))


def active_feature_families(args: argparse.Namespace) -> set[str]:
    families = set(args.feature_family or DEFAULT_FEATURE_FAMILIES)
    if getattr(args, "no_case_features", False):
        families.discard("case_feature")
        families.discard("justice_case_feature")
    return families


def feature_names(
    case: dict,
    justice_slug: str,
    include_case_features: bool = True,
    feature_families: set[str] | None = None,
) -> list[str]:
    families = set(feature_families or DEFAULT_FEATURE_FAMILIES)
    if not include_case_features:
        families.discard("case_feature")
        families.discard("justice_case_feature")
    features = ["bias"]
    if "justice" in families:
        features.append(f"justice={justice_slug}")
    issue_tags = _issue_tags(case)
    lower_court = _clean(case.get("lower_court_history"))
    for tag in issue_tags:
        if "issue" in families:
            features.append(f"issue={tag}")
        if "justice_issue" in families:
            features.append(f"justice_issue={justice_slug}|{tag}")
    if lower_court:
        if "lower_court" in families:
            features.append(f"lower_court={lower_court}")
        if "justice_lower_court" in families:
            features.append(f"justice_lower_court={justice_slug}|{lower_court}")
    if "case_feature" in families or "justice_case_feature" in families:
        for case_feature in case_characterization_feature_values(case, justice_slug=justice_slug):
            if "case_feature" in families:
                features.append(f"case_feature={case_feature}")
            if "justice_case_feature" in families:
                features.append(f"justice_case_feature={justice_slug}|{case_feature}")
    return features


def build_examples(
    cases: list[dict],
    include_case_features: bool = True,
    feature_families: set[str] | None = None,
) -> list[tuple[list[str], int]]:
    examples = []
    for case in cases:
        for justice_slug, vote in _actual_votes(case).items():
            if vote not in VALID_VOTES:
                continue
            examples.append(
                (
                    feature_names(
                        case,
                        justice_slug,
                        include_case_features=include_case_features,
                        feature_families=feature_families,
                    ),
                    1 if vote == "first_party" else 0,
                )
            )
    return examples


def prune_examples(
    examples: list[tuple[list[str], int]],
    min_support: int = 2,
) -> tuple[list[tuple[list[str], int]], set[str]]:
    counts: Counter[str] = Counter()
    for features, _label in examples:
        counts.update(features)
    allowed = {name for name, count in counts.items() if name == "bias" or count >= min_support}
    pruned = [([name for name in features if name in allowed], label) for features, label in examples]
    return pruned, allowed


def train_logistic(
    examples: list[tuple[list[str], int]],
    epochs: int = 120,
    learning_rate: float = 0.08,
    l2: float = 0.02,
) -> dict[str, float]:
    weights: dict[str, float] = {}
    if not examples:
        return weights
    for _epoch in range(epochs):
        for features, label in examples:
            score = sum(weights.get(feature, 0.0) for feature in features)
            error = _sigmoid(score) - label
            unique_features = set(features)
            for feature in unique_features:
                penalty = 0.0 if feature == "bias" else l2 * weights.get(feature, 0.0)
                weights[feature] = weights.get(feature, 0.0) - learning_rate * (error + penalty)
    return weights


def predict_probability(features: list[str], weights: dict[str, float], allowed_features: set[str]) -> float:
    score = sum(weights.get(feature, 0.0) for feature in features if feature in allowed_features)
    return _sigmoid(score)


def prediction_row(
    case: dict,
    justice_slug: str,
    probability: float,
    model_name: str,
    active_features: list[str],
    training_example_count: int,
) -> dict:
    as_of = parse_date(case.get("decision_date", ""))
    actual_vote = _actual_votes(case).get(justice_slug, "unknown")
    predicted_vote = "first_party" if probability >= 0.5 else "second_party"
    return {
        "actual_vote": actual_vote,
        "case_id": case["case_id"],
        "case_name": case.get("case_name", ""),
        "cohort": cohort_label(justice_slug, as_of) if as_of is not None else "unknown",
        "confidence": max(probability, 1.0 - probability),
        "correct": predicted_vote == actual_vote,
        "decision_date": case.get("decision_date", ""),
        "issue_tags": case.get("issue_tags", []),
        "justice": get_profiles({justice_slug})[0].name,
        "justice_slug": justice_slug,
        "model": model_name,
        "predicted_vote": predicted_vote,
        "probability_first_party": probability,
        "response": (
            "SIMULATED EDUCATIONAL OUTPUT: trainable structured-feature model. "
            f"Predicted {predicted_vote} with probability_first_party={probability:.3f}."
        ),
        "retrieved_count": 0,
        "retrieved_sources": [],
        "structured_model": {
            "active_feature_count": len(active_features),
            "training_example_count": training_example_count,
        },
        "years_on_court": years_on_court(justice_slug, as_of) if as_of is not None else None,
    }


def predict_structured_rows(
    target_cases: list[dict],
    training_cases: list[dict],
    *,
    model_name: str,
    feature_families: set[str],
    no_case_features: bool = False,
    epochs: int = 120,
    learning_rate: float = 0.08,
    l2: float = 0.02,
    min_feature_support: int = 2,
) -> list[dict]:
    rows = []
    profiles = get_profiles()
    families = set(feature_families)
    if no_case_features:
        families.discard("case_feature")
        families.discard("justice_case_feature")
    for case in target_cases:
        temporal_training = training_rows_before(training_cases, case)
        examples = build_examples(
            temporal_training,
            include_case_features=not no_case_features,
            feature_families=families,
        )
        examples, allowed_features = prune_examples(examples, min_support=min_feature_support)
        weights = train_logistic(
            examples,
            epochs=epochs,
            learning_rate=learning_rate,
            l2=l2,
        )
        participating = set(case.get("participating_justices") or [])
        for profile in profiles:
            if participating and profile.slug not in participating:
                continue
            features = feature_names(
                case,
                profile.slug,
                include_case_features=not no_case_features,
                feature_families=families,
            )
            probability = predict_probability(features, weights, allowed_features)
            row = prediction_row(
                case,
                profile.slug,
                probability,
                model_name,
                [feature for feature in features if feature in allowed_features],
                len(examples),
            )
            row["structured_model"].update(
                {
                    "feature_families": sorted(families),
                    "no_case_features": no_case_features,
                }
            )
            rows.append(row)
    return rows


def run_structured_model(args: argparse.Namespace) -> list[dict]:
    feature_map = read_feature_map(args.case_features)
    target_cases = apply_case_features(read_jsonl(args.cases), feature_map)
    training_cases = []
    for path in args.training_cases:
        training_cases.extend(apply_case_features(read_jsonl(path), feature_map))
    rows = predict_structured_rows(
        target_cases,
        training_cases,
        model_name=args.model_name,
        feature_families=active_feature_families(args),
        no_case_features=args.no_case_features,
        epochs=args.epochs,
        learning_rate=args.learning_rate,
        l2=args.l2,
        min_feature_support=args.min_feature_support,
    )
    write_jsonl(args.output, rows)
    return rows


def write_score(path: Path, rows: list[dict]) -> dict:
    score = score_predictions(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
    return score


def run_gate(args: argparse.Namespace) -> list[dict]:
    fallback_rows = {
        (row["case_id"], row["justice_slug"]): row
        for row in read_jsonl(args.fallback_predictions)
    }
    structured_rows = {
        (row["case_id"], row["justice_slug"]): row
        for row in read_jsonl(args.structured_predictions)
    }
    rows = []
    for key in sorted(set(fallback_rows) & set(structured_rows)):
        fallback = fallback_rows[key]
        structured = structured_rows[key]
        structured_confidence = float(structured.get("confidence") or 0.5)
        fallback_confidence = float(fallback.get("confidence") or 0.5)
        confidence_edge = structured_confidence - fallback_confidence
        predictions_differ = structured.get("predicted_vote") != fallback.get("predicted_vote")
        use_structured = (
            predictions_differ
            and structured_confidence >= args.min_structured_confidence
            and confidence_edge >= args.min_confidence_edge
        )
        source = "structured" if use_structured else "fallback"
        chosen = structured if use_structured else fallback
        row = dict(chosen)
        row.update(
            {
                "correct": chosen.get("predicted_vote") == chosen.get("actual_vote"),
                "fallback_confidence": fallback_confidence,
                "fallback_model": fallback.get("model"),
                "fallback_predicted_vote": fallback.get("predicted_vote"),
                "gate_source": source,
                "model": args.model_name,
                "structured_confidence": structured_confidence,
                "structured_predicted_vote": structured.get("predicted_vote"),
            }
        )
        rows.append(row)
    write_jsonl(args.output, rows)
    return rows


def write_comparison(path: Path, baseline_rows: list[dict], candidate_rows: list[dict]) -> dict:
    comparison = compare_prediction_runs(baseline_rows, candidate_rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(comparison, indent=2, sort_keys=True), encoding="utf-8")
    return comparison


def row_key(row: dict) -> tuple[str, str]:
    return (row["case_id"], row["justice_slug"])


def load_featured_cases(paths: list[Path], feature_map: dict[str, dict]) -> list[dict]:
    cases = []
    for path in paths:
        cases.extend(apply_case_features(read_jsonl(path), feature_map))
    return cases


def validation_null_rows(args: argparse.Namespace, validation_path: Path) -> list[dict]:
    null_paths = getattr(args, "selector_null_predictions", None) or []
    validation_paths = getattr(args, "selector_validation_cases", None) or []
    for candidate_path, null_path in zip(validation_paths, null_paths, strict=False):
        if candidate_path.resolve() == validation_path.resolve():
            return read_jsonl(null_path)
    return []


def score_rows_against_cases(rows: list[dict], cases: list[dict]) -> dict:
    valid_keys = {
        (case["case_id"], justice_slug)
        for case in cases
        for justice_slug in _actual_votes(case)
    }
    filtered_rows = [row for row in rows if row_key(row) in valid_keys]
    scored = [row for row in filtered_rows if row.get("actual_vote") not in {"", "unknown"}]
    correct = sum(1 for row in scored if row.get("predicted_vote") == row.get("actual_vote"))
    total = len(scored)
    return {
        "accuracy": correct / total if total else 0.0,
        "correct": correct,
        "total": total,
    }


def choose_feature_family(args: argparse.Namespace) -> tuple[str, dict]:
    feature_map = read_feature_map(args.case_features)
    validation_paths = args.selector_validation_cases
    candidate_names = args.candidate or sorted(FEATURE_FAMILY_PRESETS)
    if not validation_paths:
        raise ValueError("At least one --selector-validation-cases path is required.")
    if getattr(args, "selector_null_predictions", None) and len(args.selector_null_predictions) != len(
        validation_paths
    ):
        raise ValueError("--selector-null-predictions must be provided once per selector validation split.")
    null_score_by_path = {}
    null_scores = []
    null_correct = 0
    null_total = 0
    candidate_scores = []
    for candidate_name in candidate_names:
        if candidate_name not in FEATURE_FAMILY_PRESETS:
            raise ValueError(f"Unknown candidate feature preset: {candidate_name}")
        families, no_case_features = FEATURE_FAMILY_PRESETS[candidate_name]
        candidate_rows = []
        by_validation_split = {}
        for validation_path in validation_paths:
            validation_training_paths = [
                path for path in args.training_cases if path.resolve() != validation_path.resolve()
            ]
            validation_training_cases = load_featured_cases(validation_training_paths, feature_map)
            validation_cases = apply_case_features(read_jsonl(validation_path), feature_map)
            if not candidate_scores:
                null_rows = validation_null_rows(args, validation_path)
                if null_rows:
                    null_overall = score_rows_against_cases(null_rows, validation_cases)
                    null_scores.append({"path": str(validation_path), **null_overall})
                    null_score_by_path[str(validation_path)] = null_overall
                    null_correct += int(null_overall["correct"])
                    null_total += int(null_overall["total"])
            rows = predict_structured_rows(
                validation_cases,
                validation_training_cases,
                model_name=f"{args.model_name}_{candidate_name}_selector_probe",
                feature_families=families,
                no_case_features=no_case_features,
                epochs=args.epochs,
                learning_rate=args.learning_rate,
                l2=args.l2,
                min_feature_support=args.min_feature_support,
            )
            candidate_rows.extend(rows)
            by_validation_split[str(validation_path)] = score_predictions(rows)["overall"]
        overall = score_predictions(candidate_rows)["overall"]
        split_margins = {}
        for path, split_score in by_validation_split.items():
            if path in null_score_by_path:
                split_margins[path] = int(split_score["correct"]) - int(null_score_by_path[path]["correct"])
        min_split_margin = min(split_margins.values()) if split_margins else None
        candidate_scores.append(
            {
                "candidate": candidate_name,
                "accuracy": overall["accuracy"],
                "correct": overall["correct"],
                "feature_families": sorted(
                    set(families)
                    - ({"case_feature", "justice_case_feature"} if no_case_features else set())
                ),
                "margin_over_null": int(overall["correct"]) - null_correct if null_total else None,
                "min_split_margin_over_null": min_split_margin,
                "no_case_features": no_case_features,
                "split_margins_over_null": split_margins,
                "total": overall["total"],
                "validation_splits": by_validation_split,
            }
        )
    candidate_scores.sort(key=lambda row: (-row["correct"], -row["accuracy"], row["candidate"]))
    min_margin = int(getattr(args, "min_selector_null_margin", 0) or 0)
    require_each_split = bool(getattr(args, "require_each_selector_split_null_margin", False))
    selected_score = candidate_scores[0]
    selected = selected_score["candidate"]
    if null_total:
        eligible_scores = []
        for score in candidate_scores:
            aggregate_ok = int(score["margin_over_null"]) >= min_margin
            split_ok = (
                not require_each_split
                or (
                    score["min_split_margin_over_null"] is not None
                    and int(score["min_split_margin_over_null"]) >= min_margin
                )
            )
            if aggregate_ok and split_ok:
                eligible_scores.append(score)
        if eligible_scores:
            eligible_scores.sort(key=lambda row: (-row["correct"], -row["accuracy"], row["candidate"]))
            selected_score = eligible_scores[0]
            selected = selected_score["candidate"]
        else:
            selected = NULL_SELECTION
    best_margin = selected_score["margin_over_null"] if null_total else None
    manifest = {
        "candidate_scores": candidate_scores,
        "min_selector_null_margin": min_margin,
        "null_correct": null_correct if null_total else None,
        "null_scores": null_scores,
        "null_total": null_total if null_total else None,
        "require_each_selector_split_null_margin": require_each_split,
        "selected_candidate_margin_over_null": best_margin,
        "selector_probe_training_rule": "for each selector validation split, train on declared training cases except that validation split, then apply per-case temporal cutoff",
        "selection_rule": "highest_correct_then_accuracy_then_candidate_name_on_selector_validation_cases; optional null guard selects fallback when best candidate margin is below min_selector_null_margin",
        "selected_candidate": selected,
        "selector_validation_cases": [str(path) for path in validation_paths],
        "training_cases": [str(path) for path in args.training_cases],
    }
    return selected, manifest


def run_selector(args: argparse.Namespace) -> tuple[list[dict], dict]:
    feature_map = read_feature_map(args.case_features)
    selected, manifest = choose_feature_family(args)
    target_cases = apply_case_features(read_jsonl(args.cases), feature_map)
    training_cases = load_featured_cases(args.training_cases, feature_map)
    if selected == NULL_SELECTION:
        if not args.target_null_predictions:
            raise ValueError("--target-null-predictions is required when the selector can choose the null fallback.")
        case_by_id = {case["case_id"]: case for case in target_cases}
        valid_keys = {
            (case["case_id"], justice_slug)
            for case in target_cases
            for justice_slug in _actual_votes(case)
        }
        rows = []
        for source_row in read_jsonl(args.target_null_predictions):
            if row_key(source_row) not in valid_keys:
                continue
            case = case_by_id[source_row["case_id"]]
            justice_slug = source_row["justice_slug"]
            as_of = parse_date(case.get("decision_date", ""))
            row = dict(source_row)
            row.update(
                {
                    "case_name": case.get("case_name", row.get("case_name", "")),
                    "cohort": row.get("cohort") or (cohort_label(justice_slug, as_of) if as_of is not None else "unknown"),
                    "correct": row.get("predicted_vote") == row.get("actual_vote"),
                    "decision_date": case.get("decision_date", row.get("decision_date", "")),
                    "issue_tags": case.get("issue_tags", row.get("issue_tags", [])),
                    "justice": row.get("justice") or get_profiles({justice_slug})[0].name,
                    "model": args.model_name,
                    "retrieved_count": row.get("retrieved_count", 0),
                    "retrieved_sources": row.get("retrieved_sources", []),
                    "selector_source_model": source_row.get("model"),
                    "structured_model": {
                        "selected_feature_family_preset": selected,
                        "selection_reason": "null_guard_fallback",
                    },
                    "years_on_court": row.get("years_on_court")
                    if row.get("years_on_court") is not None
                    else (years_on_court(justice_slug, as_of) if as_of is not None else None),
                }
            )
            rows.append(row)
    else:
        families, no_case_features = FEATURE_FAMILY_PRESETS[selected]
        rows = predict_structured_rows(
            target_cases,
            training_cases,
            model_name=args.model_name,
            feature_families=families,
            no_case_features=no_case_features,
            epochs=args.epochs,
            learning_rate=args.learning_rate,
            l2=args.l2,
            min_feature_support=args.min_feature_support,
        )
    for row in rows:
        row.setdefault("structured_model", {})["selected_feature_family_preset"] = selected
    write_jsonl(args.output, rows)
    score = score_predictions(rows)
    manifest.update(
        {
            "score": score,
            "target_cases": str(args.cases),
        }
    )
    args.manifest_output.parent.mkdir(parents=True, exist_ok=True)
    args.manifest_output.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    return rows, manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Run structured-feature SCOTUS vote models.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--cases", type=Path, required=True)
    run_parser.add_argument("--training-cases", type=Path, action="append", required=True)
    run_parser.add_argument("--case-features", type=Path, default=None)
    run_parser.add_argument("--output", type=Path, required=True)
    run_parser.add_argument("--score-output", type=Path, required=True)
    run_parser.add_argument("--epochs", type=int, default=120)
    run_parser.add_argument("--learning-rate", type=float, default=0.08)
    run_parser.add_argument("--l2", type=float, default=0.02)
    run_parser.add_argument("--min-feature-support", type=int, default=2)
    run_parser.add_argument("--model-name", default="structured_logistic_v1")
    run_parser.add_argument("--no-case-features", action="store_true")
    run_parser.add_argument(
        "--feature-family",
        action="append",
        choices=sorted(DEFAULT_FEATURE_FAMILIES),
        help=(
            "Feature family to include. May be repeated. Defaults to all families. "
            "--no-case-features still removes case_feature and justice_case_feature."
        ),
    )

    gate_parser = subparsers.add_parser("gate")
    gate_parser.add_argument("--fallback-predictions", type=Path, required=True)
    gate_parser.add_argument("--structured-predictions", type=Path, required=True)
    gate_parser.add_argument("--output", type=Path, required=True)
    gate_parser.add_argument("--score-output", type=Path, required=True)
    gate_parser.add_argument("--compare-output", type=Path, required=True)
    gate_parser.add_argument("--min-structured-confidence", type=float, default=0.58)
    gate_parser.add_argument("--min-confidence-edge", type=float, default=-1.0)
    gate_parser.add_argument("--model-name", default="structured_null_gate_v1")

    select_parser = subparsers.add_parser("select")
    select_parser.add_argument("--cases", type=Path, required=True)
    select_parser.add_argument("--training-cases", type=Path, action="append", required=True)
    select_parser.add_argument("--selector-validation-cases", type=Path, action="append", required=True)
    select_parser.add_argument("--case-features", type=Path, default=None)
    select_parser.add_argument("--output", type=Path, required=True)
    select_parser.add_argument("--score-output", type=Path, required=True)
    select_parser.add_argument("--manifest-output", type=Path, required=True)
    select_parser.add_argument("--candidate", action="append", choices=sorted(FEATURE_FAMILY_PRESETS))
    select_parser.add_argument(
        "--selector-null-predictions",
        type=Path,
        action="append",
        help="Null/fallback predictions for each selector validation split, in the same order.",
    )
    select_parser.add_argument(
        "--target-null-predictions",
        type=Path,
        help="Null/fallback predictions to emit when the selector null guard blocks all candidates.",
    )
    select_parser.add_argument("--min-selector-null-margin", type=int, default=0)
    select_parser.add_argument("--require-each-selector-split-null-margin", action="store_true")
    select_parser.add_argument("--epochs", type=int, default=120)
    select_parser.add_argument("--learning-rate", type=float, default=0.08)
    select_parser.add_argument("--l2", type=float, default=0.02)
    select_parser.add_argument("--min-feature-support", type=int, default=2)
    select_parser.add_argument("--model-name", default="structured_family_selector_v1")
    args = parser.parse_args()

    if args.command == "run":
        rows = run_structured_model(args)
        score = write_score(args.score_output, rows)
        print(
            json.dumps(
                {"predictions": str(args.output), "score": str(args.score_output), **score["overall"]},
                indent=2,
            )
        )
    elif args.command == "gate":
        rows = run_gate(args)
        score = write_score(args.score_output, rows)
        comparison = write_comparison(
            args.compare_output,
            read_jsonl(args.fallback_predictions),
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
    elif args.command == "select":
        rows, manifest = run_selector(args)
        score = write_score(args.score_output, rows)
        print(
            json.dumps(
                {
                    "manifest": str(args.manifest_output),
                    "predictions": str(args.output),
                    "score": str(args.score_output),
                    "selected_candidate": manifest["selected_candidate"],
                    **score["overall"],
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
