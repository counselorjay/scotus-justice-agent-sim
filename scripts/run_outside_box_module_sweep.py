#!/usr/bin/env python3
from __future__ import annotations

import argparse
import itertools
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl
from scotus_sim.justice_dates import cohort_label, parse_date, years_on_court
from scotus_sim.profiles import get_profiles


MODULES = [
    "oral_argument_proxy",
    "case_theory",
    "coalition_shape",
    "lower_reasoning_proxy",
    "null_failure_detector",
]
SEQUENCES = [
    ("oral_argument_proxy", "case_theory", "coalition_shape", "lower_reasoning_proxy", "null_failure_detector"),
    ("case_theory", "lower_reasoning_proxy", "coalition_shape", "oral_argument_proxy", "null_failure_detector"),
    ("lower_reasoning_proxy", "case_theory", "null_failure_detector", "coalition_shape", "oral_argument_proxy"),
    ("coalition_shape", "case_theory", "lower_reasoning_proxy", "oral_argument_proxy", "null_failure_detector"),
    ("null_failure_detector", "case_theory", "lower_reasoning_proxy", "coalition_shape", "oral_argument_proxy"),
]
VALID_VOTES = {"first_party", "second_party"}


def clean(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value or "").lower()).strip("_") or "none"


def bucket(value: int, cuts: tuple[int, int, int]) -> str:
    if value <= cuts[0]:
        return "none"
    if value <= cuts[1]:
        return "low"
    if value <= cuts[2]:
        return "medium"
    return "high"


def sigmoid(value: float) -> float:
    if value < -35:
        return 0.0
    if value > 35:
        return 1.0
    return 1.0 / (1.0 + math.exp(-value))


def logit(probability: float) -> float:
    clipped = min(max(probability, 0.001), 0.999)
    return math.log(clipped / (1.0 - clipped))


def smooth(first_count: float, total: float, alpha: float = 1.0) -> float:
    return (first_count + alpha) / (total + (2 * alpha)) if total else 0.5


def actual_votes(case: dict) -> dict[str, str]:
    votes = case.get("actual_votes", {})
    return votes if isinstance(votes, dict) else {}


def text_stats(text_manifest: Path | None) -> dict[str, dict[str, int]]:
    stats: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    if not text_manifest or not text_manifest.exists():
        return {}
    for row in read_jsonl(text_manifest):
        case_id = row.get("case_id")
        role = clean(row.get("role"))
        if not case_id:
            continue
        stats[case_id]["document_count"] += 1
        stats[case_id][f"role_{role}"] += 1
        stats[case_id]["text_chars"] += int(row.get("text_char_count") or 0)
    return {case_id: dict(values) for case_id, values in stats.items()}


def scdb(case: dict, key: str) -> str:
    row = case.get("scdb", {})
    return clean(row.get(key)) if isinstance(row, dict) else "none"


def issue_tags(case: dict) -> list[str]:
    return [clean(tag) for tag in case.get("issue_tags", []) if clean(tag)]


def case_theory_features(case: dict, justice: str, _stats: dict[str, int]) -> list[str]:
    features = ["case_theory=bias", f"justice={justice}"]
    for field in ["issue", "issueArea", "jurisdiction", "petitioner", "respondent", "certReason"]:
        features.append(f"scdb_{field}={scdb(case, field)}")
    for tag in issue_tags(case):
        features.append(f"issue_tag={tag}")
        features.append(f"justice_issue={justice}|{tag}")
    return features


def lower_reasoning_features(case: dict, justice: str, _stats: dict[str, int]) -> list[str]:
    features = ["lower_reasoning=bias", f"justice={justice}"]
    for field in ["caseSource", "caseOrigin", "lcDisposition", "lcDispositionDirection", "lcDisagreement", "certReason"]:
        features.append(f"scdb_{field}={scdb(case, field)}")
        features.append(f"justice_scdb_{field}={justice}|{scdb(case, field)}")
    features.append(f"lower_court_history={clean(case.get('lower_court_history'))}")
    return features


def oral_proxy_features(case: dict, justice: str, stats: dict[str, int]) -> list[str]:
    features = ["oral_proxy=bias", f"justice={justice}"]
    merits_pair = stats.get("role_merits_brief_petitioner", 0) > 0 and stats.get("role_merits_brief_respondent", 0) > 0
    features.extend(
        [
            f"oral_proxy_merits_pair={str(merits_pair).lower()}",
            f"oral_proxy_amicus_volume={bucket(stats.get('role_amicus_brief', 0), (0, 5, 20))}",
            f"oral_proxy_doc_volume={bucket(stats.get('document_count', 0), (0, 20, 80))}",
            f"oral_proxy_text_volume={bucket(stats.get('text_chars', 0), (0, 100_000, 1_000_000))}",
            f"oral_proxy_reply={str(stats.get('role_reply_brief', 0) > 0).lower()}",
        ]
    )
    return features


def coalition_bucket(case: dict) -> str:
    votes = Counter(vote for vote in actual_votes(case).values() if vote in VALID_VOTES)
    total = votes["first_party"] + votes["second_party"]
    if total == 0:
        return "unknown"
    minority = min(votes["first_party"], votes["second_party"])
    if minority == 0:
        return "unanimous"
    if minority <= 2:
        return "lopsided"
    return "divided"


def coalition_features(case: dict, justice: str, _stats: dict[str, int]) -> list[str]:
    # Target features avoid actual vote labels; training labels use coalition_bucket only inside learned priors.
    features = ["coalition_shape=bias", f"justice={justice}", f"cohort={cohort_label(justice, parse_date(case.get('decision_date', '')))}"]
    for field in ["issueArea", "issue", "jurisdiction", "certReason", "caseSource"]:
        features.append(f"coalition_context_{field}={scdb(case, field)}")
    for tag in issue_tags(case):
        features.append(f"coalition_issue={tag}")
    return features


def null_failure_features(case: dict, justice: str, stats: dict[str, int]) -> list[str]:
    features = ["null_failure=bias", f"justice={justice}", f"cohort={cohort_label(justice, parse_date(case.get('decision_date', '')))}"]
    for tag in issue_tags(case):
        features.append(f"issue_tag={tag}")
        features.append(f"justice_issue={justice}|{tag}")
    for field in ["issueArea", "issue", "caseSource", "lcDisposition", "lcDispositionDirection", "certReason"]:
        features.append(f"scdb_{field}={scdb(case, field)}")
    features.append(f"brief_depth={bucket(stats.get('document_count', 0), (0, 20, 80))}")
    return features


FEATURE_BUILDERS = {
    "case_theory": case_theory_features,
    "coalition_shape": coalition_features,
    "lower_reasoning_proxy": lower_reasoning_features,
    "null_failure_detector": null_failure_features,
    "oral_argument_proxy": oral_proxy_features,
}


def build_counts(cases: list[dict], module: str, stats_by_case: dict[str, dict[str, int]]) -> dict[str, list[float]]:
    counts: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    builder = FEATURE_BUILDERS[module]
    for case in cases:
        case_stats = stats_by_case.get(case["case_id"], {})
        for justice, vote in actual_votes(case).items():
            if vote not in VALID_VOTES:
                continue
            if module == "null_failure_detector" and vote == "first_party":
                continue
            outcome = 1.0 if vote == "first_party" else 0.0
            for feature in builder(case, justice, case_stats):
                counts[feature][0] += outcome
                counts[feature][1] += 1.0
    return counts


def module_probability(case: dict, justice: str, module: str, counts: dict[str, list[float]], stats_by_case: dict[str, dict[str, int]]) -> tuple[float, list[dict]]:
    builder = FEATURE_BUILDERS[module]
    features = builder(case, justice, stats_by_case.get(case["case_id"], {}))
    evidence = []
    weighted_logit = 0.0
    total_weight = 0.0
    for feature in features:
        first_count, total = counts.get(feature, [0.0, 0.0])
        if total <= 0:
            continue
        probability = smooth(first_count, total)
        weight = min(3.0, 0.5 + math.log1p(total))
        weighted_logit += logit(probability) * weight
        total_weight += weight
        evidence.append({"feature": feature, "probability_first_party": probability, "support": int(total), "weight": weight})
    if total_weight <= 0:
        return 1.0, []
    probability = sigmoid(weighted_logit / total_weight)
    if module == "null_failure_detector":
        # This module is allowed to identify second-party exceptions only when its learned signal is strong.
        return (0.0 if probability < 0.42 and evidence else 1.0), evidence
    return probability, evidence


def prediction_row(case: dict, justice: str, probability: float, model: str, evidence: list[dict], meta: dict) -> dict:
    actual = actual_votes(case).get(justice, "unknown")
    vote = "first_party" if probability >= 0.5 else "second_party"
    as_of = parse_date(case.get("decision_date", ""))
    return {
        "actual_vote": actual,
        "case_id": case["case_id"],
        "case_name": case.get("case_name", ""),
        "cohort": cohort_label(justice, as_of) if as_of else "unknown",
        "confidence": max(probability, 1.0 - probability),
        "correct": vote == actual,
        "decision_date": case.get("decision_date", ""),
        "issue_tags": case.get("issue_tags", []),
        "justice": get_profiles({justice})[0].name,
        "justice_slug": justice,
        "model": model,
        "outside_box_module": meta,
        "predicted_vote": vote,
        "probability_first_party": probability,
        "response": "SIMULATED EDUCATIONAL OUTPUT: outside-box leakage-safe module sweep.",
        "retrieved_count": 0,
        "retrieved_sources": [],
        "statistical_features": evidence[:20],
        "years_on_court": years_on_court(justice, as_of) if as_of else None,
    }


def average_probability(probabilities: list[float]) -> float:
    if not probabilities:
        return 1.0
    return sum(probabilities) / len(probabilities)


def sequence_probability(module_probs: dict[str, tuple[float, list[dict]]], order: tuple[str, ...], threshold: float) -> tuple[float, str]:
    for module in order:
        probability = module_probs[module][0]
        if max(probability, 1 - probability) >= threshold:
            return probability, module
    return 1.0, "always_first_fallback"


def run_fold(
    train_cases: list[dict],
    test_cases: list[dict],
    *,
    fold_id: str,
    stats_by_case: dict[str, dict[str, int]],
    sequence_threshold: float,
) -> dict[str, list[dict]]:
    counts_by_module = {module: build_counts(train_cases, module, stats_by_case) for module in MODULES}
    combos = [(module,) for module in MODULES]
    combos.extend(itertools.combinations(MODULES, 2))
    combos.append(tuple(MODULES))
    rows_by_candidate: dict[str, list[dict]] = defaultdict(list)
    for case in test_cases:
        for justice in case.get("participating_justices", []):
            module_probs = {
                module: module_probability(case, justice, module, counts_by_module[module], stats_by_case)
                for module in MODULES
            }
            for combo in combos:
                name = "combo_" + "__".join(combo)
                probability = average_probability([module_probs[module][0] for module in combo])
                evidence = [item for module in combo for item in module_probs[module][1][:4]]
                rows_by_candidate[name].append(
                    prediction_row(
                        case,
                        justice,
                        probability,
                        f"outside_box_{name}",
                        evidence,
                        {"fold_id": fold_id, "kind": "combination", "modules": list(combo)},
                    )
                )
            for idx, order in enumerate(SEQUENCES, 1):
                probability, selected = sequence_probability(module_probs, order, sequence_threshold)
                rows_by_candidate[f"sequence_{idx}"].append(
                    prediction_row(
                        case,
                        justice,
                        probability,
                        f"outside_box_sequence_{idx}",
                        module_probs.get(selected, (probability, []))[1],
                        {
                            "fold_id": fold_id,
                            "kind": "sequence",
                            "order": list(order),
                            "selected_module": selected,
                            "threshold": sequence_threshold,
                        },
                    )
                )
    return rows_by_candidate


def summarize(results: list[dict], baseline_summary: dict) -> dict:
    aggregate: dict[str, dict[str, int | float]] = {}
    by_fold: dict[str, dict[str, dict]] = {}
    for row in results:
        aggregate.setdefault(row["candidate"], {"correct": 0, "total": 0})
        aggregate[row["candidate"]]["correct"] += row["correct"]
        aggregate[row["candidate"]]["total"] += row["total"]
        by_fold.setdefault(row["fold_id"], {})[row["candidate"]] = row
    for score in aggregate.values():
        score["accuracy"] = score["correct"] / score["total"] if score["total"] else None
    always_by_fold = {
        fold_id: fold_scores["always_first_party"]["correct"]
        for fold_id, fold_scores in baseline_summary["folds"].items()
    }
    fold_deltas = {}
    robust = []
    for candidate in sorted(aggregate):
        deltas = {}
        for fold_id, fold_rows in sorted(by_fold.items()):
            deltas[fold_id] = fold_rows[candidate]["correct"] - always_by_fold[fold_id]
        fold_deltas[candidate] = deltas
        if all(delta > 0 for delta in deltas.values()):
            robust.append(candidate)
    ranked = sorted(
        aggregate.items(),
        key=lambda item: (-int(item[1]["correct"]), item[0]),
    )
    return {
        "aggregate": dict(sorted(aggregate.items())),
        "fold_deltas_vs_always_first": fold_deltas,
        "promotion_guard": {
            "null_model": "always_first_party",
            "robust_null_beaters": robust,
            "rule": "candidate must beat always_first_party by at least one vote on every rolling fold",
        },
        "top_results": [{"candidate": name, **score} for name, score in ranked[:12]],
    }


def render_markdown(summary: dict, baseline_summary: dict) -> str:
    null = baseline_summary["aggregate"]["always_first_party"]
    lines = [
        "# Outside-Box Module Sweep",
        "",
        "Leakage-safe module, combination, and sequence sweep.",
        "",
        f"- Always-first reference: {null['correct']}/{null['total']} ({null['accuracy']:.2%})",
        f"- Robust null beaters: {len(summary['promotion_guard']['robust_null_beaters'])}",
        "",
        "## Top Results",
        "",
    ]
    for result in summary["top_results"]:
        delta = result["correct"] - null["correct"]
        lines.append(f"- `{result['candidate']}`: {result['correct']}/{result['total']} ({result['accuracy']:.2%}), delta {delta:+d}")
    lines.extend(["", "## Guard", "", f"- {summary['promotion_guard']['rule']}."])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run outside-box module and sequence sweep on rolling vote folds.")
    parser.add_argument("--fold-dir", type=Path, required=True)
    parser.add_argument("--baseline-summary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--text-manifest", type=Path)
    parser.add_argument("--sequence-threshold", type=float, default=0.6)
    args = parser.parse_args()

    fold_paths = sorted(args.fold_dir.glob("rolling_year_*_test.jsonl"))
    stats_by_case = text_stats(args.text_manifest)
    results = []
    for test_path in fold_paths:
        fold_id = test_path.name.removesuffix("_test.jsonl")
        train_path = args.fold_dir / f"{fold_id}_train.jsonl"
        fold_rows = run_fold(
            read_jsonl(train_path),
            read_jsonl(test_path),
            fold_id=fold_id,
            stats_by_case=stats_by_case,
            sequence_threshold=args.sequence_threshold,
        )
        for candidate, rows in fold_rows.items():
            prediction_path = args.output_dir / "predictions" / f"{fold_id}_{candidate}.jsonl"
            score_path = args.output_dir / "scores" / f"{fold_id}_{candidate}.json"
            write_jsonl(prediction_path, rows)
            score = score_predictions(rows)
            score_path.parent.mkdir(parents=True, exist_ok=True)
            score_path.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
            results.append(
                {
                    "accuracy": score["overall"]["accuracy"],
                    "candidate": candidate,
                    "correct": score["overall"]["correct"],
                    "fold_id": fold_id,
                    "predictions": str(prediction_path),
                    "score": str(score_path),
                    "total": score["overall"]["total"],
                }
            )
    baseline_summary = json.loads(args.baseline_summary.read_text(encoding="utf-8"))
    summary = summarize(results, baseline_summary)
    summary["data_notes"] = {
        "modules": MODULES,
        "oral_argument_proxy": "Uses docket and brief-depth availability as a proxy because oral-argument transcript features are not yet ingested.",
        "sequence_threshold": args.sequence_threshold,
        "text_manifest": str(args.text_manifest) if args.text_manifest else "",
    }
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(summary, baseline_summary), encoding="utf-8")
    print(json.dumps({"markdown": str(args.markdown_output), "summary": str(args.summary_output)}, indent=2))


if __name__ == "__main__":
    main()
