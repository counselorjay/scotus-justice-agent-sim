#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions, write_jsonl


DEFAULT_CANDIDATES = {
    "always_first": "output/backtests/predictions_cases_{split}_stat_always_first_party.jsonl",
    "justice_prior": "output/backtests/predictions_cases_{split}_stat_justice_prior.jsonl",
    "behavioral": "output/backtests/predictions_cases_{split}_stat_behavioral_interactions.jsonl",
    "docket_v2_case_global": "output/backtests/predictions_cases_{split}_structured_docket_features_v2_predecision_case_global_only.jsonl",
    "det_modules_case_global": "output/backtests/predictions_cases_{split}_structured_det_modules_case_global_only.jsonl",
    "llm_v2_support_alignment_full": "output/backtests/predictions_cases_{split}_structured_llm_brief_features_v2_derived_support_alignment_full.jsonl",
    "llm_v2_party_domain_case_both": "output/backtests/predictions_cases_{split}_structured_llm_brief_features_v2_derived_party_domain_case_both_only.jsonl",
    "llm_v2_domain_only_case_global": "output/backtests/predictions_cases_{split}_structured_llm_brief_features_v2_derived_domain_only_case_global_only.jsonl",
}


def candidate_path(template: str, split: str) -> Path:
    return Path(template.format(split=split))


def candidate_score(template: str, split: str) -> dict | None:
    path = candidate_path(template, split)
    if not path.exists():
        return None
    score = score_predictions(read_jsonl(path))["overall"]
    return {"correct": int(score["correct"]), "total": int(score["total"]), "accuracy": float(score["accuracy"])}


def choose_candidate(
    candidates: dict[str, str],
    target_split: str,
    validation_splits: list[str],
    null_candidate: str,
    min_margin_each_split: int,
) -> tuple[str, dict]:
    null_template = candidates[null_candidate]
    null_scores = {
        split: candidate_score(null_template, split)
        for split in validation_splits
    }
    candidate_rows = []
    for name, template in candidates.items():
        split_scores = {}
        margins = {}
        available = True
        for split in validation_splits:
            score = candidate_score(template, split)
            null_score = null_scores.get(split)
            if score is None or null_score is None:
                available = False
                break
            split_scores[split] = score
            margins[split] = score["correct"] - null_score["correct"]
        if not available:
            continue
        target_score = candidate_score(template, target_split)
        if target_score is None:
            continue
        eligible = all(margin >= min_margin_each_split for margin in margins.values())
        candidate_rows.append(
            {
                "candidate": name,
                "eligible": eligible,
                "min_margin_over_null": min(margins.values()) if margins else None,
                "split_margins_over_null": margins,
                "target_score": target_score,
                "validation_scores": split_scores,
            }
        )
    eligible_rows = [row for row in candidate_rows if row["eligible"]]
    if eligible_rows:
        eligible_rows.sort(
            key=lambda row: (
                -int(row["min_margin_over_null"]),
                -sum(int(value) for value in row["split_margins_over_null"].values()),
                -int(row["target_score"]["correct"]),
                row["candidate"],
            )
        )
        selected = eligible_rows[0]["candidate"]
    else:
        selected = null_candidate
    manifest = {
        "candidate_scores": sorted(candidate_rows, key=lambda row: row["candidate"]),
        "min_margin_each_split": min_margin_each_split,
        "null_candidate": null_candidate,
        "selection_rule": "candidate must beat null by min_margin_each_split on every declared validation split; rank eligible candidates by minimum margin, total margin, target score, then name; otherwise choose null",
        "selected_candidate": selected,
        "target_split": target_split,
        "validation_splits": validation_splits,
    }
    return selected, manifest


def emit_selected_rows(candidates: dict[str, str], selected: str, target_split: str, model_name: str) -> list[dict]:
    rows = []
    for row in read_jsonl(candidate_path(candidates[selected], target_split)):
        new_row = dict(row)
        new_row["model"] = model_name
        new_row["selector_source_model"] = row.get("model")
        new_row["selector_selected_candidate"] = selected
        rows.append(new_row)
    return rows


def load_candidates(path: Path | None) -> dict[str, str]:
    if path is None:
        return dict(DEFAULT_CANDIDATES)
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Candidate config must be a JSON object mapping candidate names to path templates.")
    return {str(key): str(value) for key, value in data.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description="Select among precomputed SCOTUS prediction experts with a null guard.")
    parser.add_argument("--target-split", required=True, choices=["v6", "v7", "v8"])
    parser.add_argument("--validation-split", action="append", required=True, choices=["v6", "v7", "v8"])
    parser.add_argument("--candidates-json", type=Path)
    parser.add_argument("--null-candidate", default="always_first")
    parser.add_argument("--min-margin-each-split", type=int, default=1)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--score-output", type=Path, required=True)
    parser.add_argument("--manifest-output", type=Path, required=True)
    parser.add_argument("--model-name", default="prediction_expert_selector_v1")
    args = parser.parse_args()

    candidates = load_candidates(args.candidates_json)
    if args.null_candidate not in candidates:
        raise ValueError(f"Unknown null candidate: {args.null_candidate}")
    selected, manifest = choose_candidate(
        candidates,
        target_split=args.target_split,
        validation_splits=args.validation_split,
        null_candidate=args.null_candidate,
        min_margin_each_split=args.min_margin_each_split,
    )
    rows = emit_selected_rows(candidates, selected, args.target_split, args.model_name)
    write_jsonl(args.output, rows)
    score = score_predictions(rows)
    args.score_output.parent.mkdir(parents=True, exist_ok=True)
    args.score_output.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
    manifest["score"] = score
    args.manifest_output.parent.mkdir(parents=True, exist_ok=True)
    args.manifest_output.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    print(
        json.dumps(
            {
                "correct": score["overall"]["correct"],
                "manifest": str(args.manifest_output),
                "output": str(args.output),
                "selected_candidate": selected,
                "total": score["overall"]["total"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
