#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


PROMOTED = "promoted"
OPTIONAL_OVERLAY = "optional_overlay"
DIAGNOSTIC_ONLY = "diagnostic_only"
FROZEN_NEGATIVE = "frozen_negative"


@dataclass
class SplitResult:
    delta_vs_null: int | None = None
    correct: int | None = None
    total: int | None = None
    accuracy: float | None = None
    fold_deltas: dict[str, int] = field(default_factory=dict)
    guard_passed: bool | None = None


@dataclass
class CandidateScorecard:
    candidate_id: str
    family: str
    mode: str
    classification: str
    rationale: str
    source_paths: list[str]
    v3: SplitResult = field(default_factory=SplitResult)
    v4: SplitResult = field(default_factory=SplitResult)
    v6: SplitResult = field(default_factory=SplitResult)
    v7: SplitResult = field(default_factory=SplitResult)
    v8: SplitResult = field(default_factory=SplitResult)
    leakage_status: str = "predeclared_artifact_review"
    packet_status: str = "not_available"
    transfer_status: str = "not_applicable"


def read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def pct(value: float | None) -> str:
    if value is None:
        return ""
    return f"{value * 100:.2f}%"


def fold_guard_from_deltas(deltas: dict[str, int]) -> bool | None:
    if not deltas:
        return None
    return all(delta >= 0 for delta in deltas.values())


def aggregate_result(summary: dict[str, Any], model: str) -> SplitResult:
    aggregate = summary.get("aggregate", {}).get(model, {})
    null = summary.get("aggregate", {}).get("always_first_party", {})
    correct = aggregate.get("correct")
    null_correct = null.get("correct")
    if null_correct is None:
        if aggregate.get("total") == 3005:
            null_correct = 1936
        elif aggregate.get("total") == 2656:
            null_correct = 1691
        elif aggregate.get("total") == 108:
            null_correct = 54
    deltas = summary.get("fold_deltas_vs_always_first", {}).get(model, {})
    return SplitResult(
        delta_vs_null=correct - null_correct if correct is not None and null_correct is not None else None,
        correct=correct,
        total=aggregate.get("total"),
        accuracy=aggregate.get("accuracy"),
        fold_deltas=deltas,
        guard_passed=fold_guard_from_deltas(deltas),
    )


def selector_baseline_result(summary: dict[str, Any], model: str) -> SplitResult:
    aggregate = summary.get("aggregate", {}).get(model, {})
    deltas = summary.get("fold_deltas_vs_baseline", {})
    return SplitResult(
        delta_vs_null=aggregate.get("delta_vs_baseline"),
        correct=aggregate.get("correct"),
        total=aggregate.get("total"),
        accuracy=aggregate.get("accuracy"),
        fold_deltas=deltas,
        guard_passed=summary.get("promotion_guard", {}).get("passed", fold_guard_from_deltas(deltas)),
    )


def method_result(summary: dict[str, Any], method: str) -> SplitResult:
    method_data = summary.get("methods", {}).get(method, {})
    deltas = method_data.get("fold_deltas_vs_always_first", {})
    return SplitResult(
        delta_vs_null=method_data.get("delta_vs_always_first"),
        correct=method_data.get("correct"),
        total=method_data.get("total"),
        accuracy=method_data.get("accuracy"),
        fold_deltas=deltas,
        guard_passed=method_data.get("promotion_guard_passed", fold_guard_from_deltas(deltas)),
    )


def score_file_result(path: Path | None, null_correct: int | None) -> SplitResult:
    if path is None or not path.exists():
        return SplitResult()
    overall = read_json(path).get("overall", {})
    correct = overall.get("correct")
    total = overall.get("total")
    return SplitResult(
        delta_vs_null=correct - null_correct if correct is not None and null_correct is not None else None,
        correct=correct,
        total=total,
        accuracy=overall.get("accuracy"),
        guard_passed=None,
    )


def packet_status(v6: SplitResult, v7: SplitResult, v8: SplitResult) -> str:
    if v6.delta_vs_null is None and v7.delta_vs_null is None and v8.delta_vs_null is None:
        return "not_available"
    if v8.delta_vs_null is not None and v8.delta_vs_null < 0:
        return "fails_v8_balanced_packet"
    if v8.delta_vs_null is not None and v8.delta_vs_null > 0:
        if (v6.delta_vs_null or 0) < 0 or (v7.delta_vs_null or 0) < 0:
            return "v8_positive_but_packet_transfer_unstable"
        return "v8_positive"
    if v8.delta_vs_null == 0:
        if (v6.delta_vs_null or 0) == 0 and (v7.delta_vs_null or 0) == 0:
            return "tracks_null"
        return "v8_ties_null_packet_mixed"
    return "packet_mixed"


def oral_candidate_result(summary: dict[str, Any], candidate: str) -> SplitResult:
    candidate_data = summary.get("candidates", {}).get(candidate, {})
    aggregate = candidate_data.get("aggregate", {}).get("behavioral_with_oral_v1", {})
    deltas = candidate_data.get("fold_deltas_with_oral_vs_no_oral", {})
    return SplitResult(
        delta_vs_null=candidate_data.get("aggregate_delta_with_oral_vs_no_oral"),
        correct=aggregate.get("correct"),
        total=aggregate.get("total"),
        accuracy=aggregate.get("accuracy"),
        fold_deltas=deltas,
        guard_passed=candidate_data.get("promotion_guard", {}).get("passed", fold_guard_from_deltas(deltas)),
    )


def oral_probe_result(summary: dict[str, Any]) -> SplitResult:
    aggregate = summary.get("aggregate", {}).get("behavioral_with_oral_v1", {})
    deltas = summary.get("fold_deltas_with_oral_vs_no_oral", {})
    return SplitResult(
        delta_vs_null=summary.get("aggregate_delta_with_oral_vs_no_oral"),
        correct=aggregate.get("correct"),
        total=aggregate.get("total"),
        accuracy=aggregate.get("accuracy"),
        fold_deltas=deltas,
        guard_passed=summary.get("promotion_guard", {}).get("passed", fold_guard_from_deltas(deltas)),
    )


def best_outside_box_result(summary: dict[str, Any]) -> tuple[str, SplitResult]:
    null_correct = 1936 if summary.get("aggregate", {}).get("combo_case_theory", {}).get("total") == 3005 else 1691
    best_name = ""
    best_data: dict[str, Any] = {"correct": -1}
    for name, data in summary.get("aggregate", {}).items():
        if data.get("correct", -1) > best_data.get("correct", -1):
            best_name = name
            best_data = data
    deltas = summary.get("fold_deltas_vs_always_first", {}).get(best_name, {})
    return best_name, SplitResult(
        delta_vs_null=best_data.get("correct", 0) - null_correct,
        correct=best_data.get("correct"),
        total=best_data.get("total"),
        accuracy=best_data.get("accuracy"),
        fold_deltas=deltas,
        guard_passed=fold_guard_from_deltas(deltas),
    )


def classify(
    v3: SplitResult,
    v4: SplitResult,
    *,
    mode: str,
    force: str | None = None,
) -> str:
    if force:
        return force
    has_v3 = v3.delta_vs_null is not None
    has_v4 = v4.delta_vs_null is not None
    beats_v3 = has_v3 and v3.delta_vs_null is not None and v3.delta_vs_null > 0
    beats_v4 = has_v4 and v4.delta_vs_null is not None and v4.delta_vs_null > 0
    guard_v3 = v3.guard_passed is True
    guard_v4 = v4.guard_passed is True
    if beats_v3 and (not has_v4 or beats_v4) and guard_v3 and (not has_v4 or guard_v4):
        return PROMOTED
    if mode == "post_argument_overlay" and (beats_v3 or beats_v4):
        return OPTIONAL_OVERLAY
    if (v3.delta_vs_null or 0) < 0 or (v4.delta_vs_null or 0) < 0:
        return FROZEN_NEGATIVE
    return DIAGNOSTIC_ONLY


def transfer_status(v3: SplitResult, v4: SplitResult) -> str:
    if v3.delta_vs_null is None or v4.delta_vs_null is None:
        return "insufficient_cross_split_data"
    if v3.delta_vs_null > 0 and v4.delta_vs_null > 0:
        return "positive_aggregate_both_splits"
    if v3.delta_vs_null > 0 and v4.delta_vs_null <= 0:
        return "failed_v4_transfer"
    if v3.delta_vs_null <= 0 and v4.delta_vs_null > 0:
        return "failed_v3_transfer"
    return "no_positive_transfer"


def build_scorecard(root: Path) -> dict[str, Any]:
    paths = {
        "v3_baselines": root / "output/rolling_v3_baselines_summary.json",
        "v4_baselines": root / "output/rolling_v4_baselines_2010_2017_summary.json",
        "v3_structured": root / "output/rolling_v3_structured_sweep_summary.json",
        "v4_structured": root / "output/rolling_v4_structured_sweep_2010_2017_summary.json",
        "v3_oral_probe": root / "output/oral_arguments/oral_feature_probe_v1_v3_summary.json",
        "v4_oral_probe": root / "output/oral_arguments/oral_feature_probe_v1_v4_summary.json",
        "v3_oral_ablation": root / "output/oral_arguments/oral_feature_ablation_v1_v3_summary.json",
        "v4_oral_ablation": root / "output/oral_arguments/oral_feature_ablation_v1_v4_summary.json",
        "v3_llm_oral": root
        / "output/oral_arguments/oral_feature_probe_llm_oral_v1_stratified80_side_balanced_v3_summary.json",
        "v4_llm_oral": root
        / "output/oral_arguments/oral_feature_probe_llm_oral_v1_stratified80_side_balanced_v4_summary.json",
        "v3_llm_reliability": root / "output/oral_arguments/llm_oral_reliability_selector_v1_v3_summary.json",
        "v4_llm_reliability": root / "output/oral_arguments/llm_oral_reliability_selector_v1_v4_summary.json",
        "v3_latest": root / "output/latest_accuracy_methods_v1_summary.json",
        "v4_latest": root / "output/latest_accuracy_methods_v1_v4_transfer_summary.json",
        "v3_portfolio": root / "output/portfolio_reliability_selector_v1_v3_summary.json",
        "v4_portfolio": root / "output/portfolio_reliability_selector_v1_v4_summary.json",
        "v3_outside": root / "output/outside_box_module_sweep_v1_v3_summary.json",
        "v4_outside": root / "output/outside_box_module_sweep_v1_v4_summary.json",
        "v6_null": root / "output/backtests/score_cases_v6_stat_always_first_party.json",
        "v7_null": root / "output/backtests/score_cases_v7_stat_always_first_party.json",
        "v8_null": root / "output/backtests/score_cases_v8_stat_always_first_party.json",
    }
    data = {name: read_json(path) for name, path in paths.items() if path.exists()}
    packet_nulls = {
        "v6": data.get("v6_null", {}).get("overall", {}).get("correct", 61),
        "v7": data.get("v7_null", {}).get("overall", {}).get("correct", 78),
        "v8": data.get("v8_null", {}).get("overall", {}).get("correct", 54),
    }

    def packet_results(score_stem: str) -> tuple[SplitResult, SplitResult, SplitResult, list[str], str]:
        packet_paths = {
            "v6": root / f"output/backtests/score_cases_v6_{score_stem}.json",
            "v7": root / f"output/backtests/score_cases_v7_{score_stem}.json",
            "v8": root / f"output/backtests/score_cases_v8_{score_stem}.json",
        }
        v6 = score_file_result(packet_paths["v6"], packet_nulls["v6"])
        v7 = score_file_result(packet_paths["v7"], packet_nulls["v7"])
        v8 = score_file_result(packet_paths["v8"], packet_nulls["v8"])
        existing_paths = [str(path) for path in packet_paths.values() if path.exists()]
        return v6, v7, v8, existing_paths, packet_status(v6, v7, v8)

    candidates: list[CandidateScorecard] = []

    for model in ["always_first_party", "behavioral_interactions"]:
        v3 = aggregate_result(data["v3_baselines"], model)
        v4 = aggregate_result(data["v4_baselines"], model)
        packet_stem = "stat_always_first_party" if model == "always_first_party" else "stat_behavioral_interactions"
        v6, v7, v8, packet_paths, candidate_packet_status = packet_results(packet_stem)
        force = DIAGNOSTIC_ONLY if model == "always_first_party" else None
        rationale = (
            "Primary null benchmark used for promotion decisions."
            if model == "always_first_party"
            else "Historical justice and issue interactions underperform the null on aggregate."
        )
        candidates.append(
            CandidateScorecard(
                candidate_id=model,
                family="baseline" if model == "always_first_party" else "behavioral_interactions",
                mode="pre_decision",
                classification=classify(v3, v4, mode="pre_decision", force=force),
                rationale=rationale,
                source_paths=[str(paths["v3_baselines"]), str(paths["v4_baselines"]), *packet_paths],
                v3=v3,
                v4=v4,
                v6=v6,
                v7=v7,
                v8=v8,
                packet_status=candidate_packet_status,
                transfer_status=transfer_status(v3, v4),
            )
        )

    for model in ["lower_only", "justice_only"]:
        v3 = aggregate_result(data["v3_structured"], model) if model == "lower_only" else SplitResult()
        v4 = aggregate_result(data["v4_structured"], model) if model == "justice_only" else SplitResult()
        candidates.append(
            CandidateScorecard(
                candidate_id=f"structured_{model}",
                family="structured_sweep",
                mode="pre_decision",
                classification=FROZEN_NEGATIVE,
                rationale="Best structured sweep representatives remain below the always-first null.",
                source_paths=[str(paths["v3_structured"]), str(paths["v4_structured"])],
                v3=v3,
                v4=v4,
                transfer_status=transfer_status(v3, v4),
            )
        )

    packet_candidates = [
        (
            "structured_logistic_v1",
            "structured_packet",
            "structured_logistic_v1",
            "Structured logistic is mixed across packets: V6/V8 improve, V7 fails because the split is skewed.",
        ),
        (
            "structured_no_case_features_null_gate_060",
            "structured_packet",
            "structured_logistic_v1_no_case_features_null_gate_060",
            "Null-gated no-case-features model improves V8 but fails V6 and V7.",
        ),
        (
            "structured_docket_features_v2_case_global",
            "docket_packet",
            "structured_docket_features_v2_predecision_case_global_only",
            "Official docket features are strongest on V8 but do not transfer to V6 or V7.",
        ),
        (
            "structured_nullaware_selector_v1_eachsplit",
            "structured_selector",
            "structured_nullaware_selector_v1_eachsplit",
            "Null-aware selector protects against losses by falling back to the null, but adds no lift.",
        ),
        (
            "prediction_expert_stacker_v1_broad",
            "prediction_expert",
            "prediction_expert_stacker_v1_broad",
            "Prediction-expert stacker tracks the null on packet splits and is not a promoted improvement.",
        ),
    ]
    for candidate_id, family, score_stem, rationale in packet_candidates:
        v6, v7, v8, packet_paths, candidate_packet_status = packet_results(score_stem)
        classification = DIAGNOSTIC_ONLY
        if (v6.delta_vs_null or 0) < 0 and (v7.delta_vs_null or 0) < 0 and (v8.delta_vs_null or 0) <= 0:
            classification = FROZEN_NEGATIVE
        candidates.append(
            CandidateScorecard(
                candidate_id=candidate_id,
                family=family,
                mode="pre_decision_packet",
                classification=classification,
                rationale=rationale,
                source_paths=packet_paths,
                v6=v6,
                v7=v7,
                v8=v8,
                packet_status=candidate_packet_status,
                transfer_status="packet_level_only",
            )
        )

    oral_pairs = [
        ("raw_oral_v1", oral_probe_result(data["v3_oral_probe"]), oral_probe_result(data["v4_oral_probe"])),
        (
            "availability_volume",
            oral_candidate_result(data["v3_oral_ablation"], "availability_volume"),
            oral_candidate_result(data["v4_oral_ablation"], "availability_volume"),
        ),
        (
            "questions_only",
            oral_candidate_result(data["v3_oral_ablation"], "questions_only"),
            oral_candidate_result(data["v4_oral_ablation"], "questions_only"),
        ),
    ]
    for candidate_id, v3, v4 in oral_pairs:
        candidates.append(
            CandidateScorecard(
                candidate_id=candidate_id,
                family="oral_optional_overlay",
                mode="post_argument_overlay",
                classification=classify(v3, v4, mode="post_argument_overlay"),
                rationale="Useful aggregate lift in at least one rolling split, but fold instability blocks default promotion.",
                source_paths=[
                    str(paths["v3_oral_probe"]),
                    str(paths["v4_oral_probe"]),
                    str(paths["v3_oral_ablation"]),
                    str(paths["v4_oral_ablation"]),
                ],
                v3=v3,
                v4=v4,
                transfer_status=transfer_status(v3, v4),
            )
        )

    for candidate_id, source_v3, source_v4, family in [
        ("direct_llm_oral_labels", "v3_llm_oral", "v4_llm_oral", "llm_oral_labels"),
        ("llm_oral_reliability_selector", "v3_llm_reliability", "v4_llm_reliability", "llm_oral_labels"),
    ]:
        if "reliability" in candidate_id:
            v3 = selector_baseline_result(data[source_v3], "llm_oral_reliability_selector")
            v4 = selector_baseline_result(data[source_v4], "llm_oral_reliability_selector")
        else:
            v3 = oral_probe_result(data[source_v3])
            v4 = oral_probe_result(data[source_v4])
        candidates.append(
            CandidateScorecard(
                candidate_id=candidate_id,
                family=family,
                mode="post_argument_overlay",
                classification=FROZEN_NEGATIVE,
                rationale="LLM oral features either hurt aggregate results or failed to make useful switches.",
                source_paths=[str(paths[source_v3]), str(paths[source_v4])],
                v3=v3,
                v4=v4,
                transfer_status=transfer_status(v3, v4),
            )
        )

    for method in ["tabarena_portfolio_vote", "prior_weighted_portfolio"]:
        v3 = method_result(data["v3_latest"], method)
        v4 = method_result(data["v4_latest"], method)
        candidates.append(
            CandidateScorecard(
                candidate_id=method,
                family="latest_method_selector",
                mode="pre_decision",
                classification=classify(v3, v4, mode="pre_decision"),
                rationale="Recent-method selector shows useful diagnostics but fails transfer or fold guard.",
                source_paths=[str(paths["v3_latest"]), str(paths["v4_latest"])],
                v3=v3,
                v4=v4,
                transfer_status=transfer_status(v3, v4),
            )
        )

    for method in ["portfolio_global_reliability_gate", "portfolio_segment_reliability_gate"]:
        v3 = method_result(data["v3_portfolio"], method)
        v4 = method_result(data["v4_portfolio"], method)
        candidates.append(
            CandidateScorecard(
                candidate_id=method,
                family="portfolio_reliability_selector",
                mode="pre_decision",
                classification=FROZEN_NEGATIVE,
                rationale="Reliability gates were neutral or negative across rolling validation.",
                source_paths=[str(paths["v3_portfolio"]), str(paths["v4_portfolio"])],
                v3=v3,
                v4=v4,
                transfer_status=transfer_status(v3, v4),
            )
        )

    v3_name, v3_outside = best_outside_box_result(data["v3_outside"])
    v4_name, v4_outside = best_outside_box_result(data["v4_outside"])
    candidates.append(
        CandidateScorecard(
            candidate_id="outside_box_best_observed",
            family="module_combo_sweep",
            mode="pre_decision",
            classification=DIAGNOSTIC_ONLY,
            rationale=(
                f"Best observed V3 combo was {v3_name}; best observed V4 combo was {v4_name}. "
                "The V3 winner failed V4 transfer, so this remains a diagnostic family."
            ),
            source_paths=[str(paths["v3_outside"]), str(paths["v4_outside"])],
            v3=v3_outside,
            v4=v4_outside,
            transfer_status=transfer_status(v3_outside, v4_outside),
        )
    )

    counts: dict[str, int] = {PROMOTED: 0, OPTIONAL_OVERLAY: 0, DIAGNOSTIC_ONLY: 0, FROZEN_NEGATIVE: 0}
    for candidate in candidates:
        counts[candidate.classification] += 1

    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "promotion_rule": {
            "requirements": [
                "aggregate null beat",
                "no negative fold transfer on V3",
                "no negative fold transfer on V4 when applicable",
                "survival on V8 or successor balanced packet split when available",
                "leakage audit pass",
                "predeclared rule before miss inspection",
                "confidence and failure-mode reporting",
            ],
            "primary_null": "always_first_party",
            "v3_null": {"correct": 1936, "total": 3005, "accuracy": 0.6442595673876872},
            "v4_null": {"correct": 1691, "total": 2656, "accuracy": 0.6366716867469879},
            "v8_null": {"correct": 54, "total": 108, "accuracy": 0.5},
            "v6_packet_null": {"correct": 61, "total": 108, "accuracy": 0.5648148148148148},
            "v7_packet_null": {"correct": 78, "total": 108, "accuracy": 0.7222222222222222},
        },
        "classification_counts": counts,
        "candidates": [asdict(candidate) for candidate in candidates],
    }


def write_markdown(scorecard: dict[str, Any], path: Path) -> None:
    rows = scorecard["candidates"]
    lines = [
        "# Cross-Benchmark Scorecard V2",
        "",
        "This report applies the current promotion gate to the main SCOTUS prediction candidate families.",
        "",
        "## Promotion Gate",
        "",
        "A default predictor must beat `always_first_party` on aggregate, avoid negative fold transfer on V3 and V4, survive V8 or a successor balanced packet split, pass leakage audit, use a predeclared rule, and report confidence and failure modes.",
        "",
        "Current promoted default candidates: none.",
        "",
        "## Classification Counts",
        "",
    ]
    for key in [PROMOTED, OPTIONAL_OVERLAY, DIAGNOSTIC_ONLY, FROZEN_NEGATIVE]:
        lines.append(f"- `{key}`: {scorecard['classification_counts'][key]}")
    lines.extend(
        [
            "",
            "## Candidate Table",
            "",
            "| Candidate | Family | Class | V3 Delta | V4 Delta | V6 Delta | V7 Delta | V8 Delta | Packet Status |",
            "|---|---|---:|---:|---:|---:|---:|---:|---|",
        ]
    )
    for row in rows:
        lines.append(
            "| {candidate} | {family} | `{classification}` | {v3_delta} | {v4_delta} | {v6_delta} | {v7_delta} | {v8_delta} | {packet_status} |".format(
                candidate=row["candidate_id"],
                family=row["family"],
                classification=row["classification"],
                v3_delta="" if row["v3"]["delta_vs_null"] is None else row["v3"]["delta_vs_null"],
                v4_delta="" if row["v4"]["delta_vs_null"] is None else row["v4"]["delta_vs_null"],
                v6_delta="" if row["v6"]["delta_vs_null"] is None else row["v6"]["delta_vs_null"],
                v7_delta="" if row["v7"]["delta_vs_null"] is None else row["v7"]["delta_vs_null"],
                v8_delta="" if row["v8"]["delta_vs_null"] is None else row["v8"]["delta_vs_null"],
                packet_status=row["packet_status"],
            )
        )
    lines.extend(["", "## Notes", ""])
    for row in rows:
        lines.append(f"- `{row['candidate_id']}`: {row['rationale']}")
    lines.extend(
        [
            "",
            "## Next Validation Gap",
            "",
            "The clean benchmark now has packet survival beside V3 and V4. The next useful branch is to add a small release checklist for Annie's pending-case workflow and avoid more model tuning until real pre-decision Trump-case packets exist.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build the SCOTUS cross-benchmark scorecard.")
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument(
        "--json-output",
        type=Path,
        default=Path("output/cross_benchmark_scorecard_v2.json"),
    )
    parser.add_argument(
        "--markdown-output",
        type=Path,
        default=Path("docs/cross_benchmark_scorecard_v2.md"),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = args.root.resolve()
    scorecard = build_scorecard(root)
    json_output = root / args.json_output
    markdown_output = root / args.markdown_output
    json_output.parent.mkdir(parents=True, exist_ok=True)
    markdown_output.parent.mkdir(parents=True, exist_ok=True)
    json_output.write_text(json.dumps(scorecard, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_markdown(scorecard, markdown_output)
    print(f"Wrote {json_output}")
    print(f"Wrote {markdown_output}")


if __name__ == "__main__":
    main()
