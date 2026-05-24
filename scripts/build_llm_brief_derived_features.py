#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from scotus_sim.case_modules import government_side, party_type, side_label
from scotus_sim.evaluation import read_jsonl, write_jsonl


OPPOSITE_SIDE = {
    "first_party": "second_party",
    "second_party": "first_party",
}


def normalize_side(value: object) -> str:
    text = str(value or "").strip().lower()
    return text if text in {"first_party", "second_party"} else "unclear"


def requested_action_target_side(lower_court_winner: object, requested_action: object) -> str:
    winner = normalize_side(lower_court_winner)
    action = str(requested_action or "").strip().lower()
    if winner not in OPPOSITE_SIDE:
        return "unclear"
    if action == "affirm":
        return winner
    if action in {"reverse", "vacate"}:
        return OPPOSITE_SIDE[winner]
    return "unclear"


def participation_side(value: object) -> str:
    text = str(value or "").strip().lower()
    if text in {"petitioner_side", "amicus_petitioner"}:
        return "first_party"
    if text in {"respondent_side", "amicus_respondent"}:
        return "second_party"
    if text == "none":
        return "none"
    return "unclear"


def amicus_side(value: object) -> str:
    text = str(value or "").strip().lower()
    if text == "petitioner":
        return "first_party"
    if text == "respondent":
        return "second_party"
    if text == "both":
        return "both"
    return "unclear"


def alignment(left: str, right: str) -> str:
    if left in {"unclear", "none", "both"} or right in {"unclear", "none", "both"}:
        return "unclear"
    return "same" if left == right else "opposed"


def supports_lower_winner(side: str, lower_court_winner: str) -> str:
    winner = normalize_side(lower_court_winner)
    if side in {"unclear", "none", "both"} or winner == "unclear":
        return "unclear"
    return "yes" if side == winner else "no"


def argument_pattern(petitioner_theme: object, respondent_theme: object) -> str:
    petitioner = str(petitioner_theme or "unclear").strip().lower()
    respondent = str(respondent_theme or "unclear").strip().lower()
    if petitioner == "unclear" or respondent == "unclear":
        return "unclear"
    if petitioner == respondent:
        return f"both_{petitioner}"
    return f"{petitioner}_vs_{respondent}"


def domain_bucket(domain: object, axis: object) -> str:
    domain_text = str(domain or "unclear").strip().lower()
    axis_text = str(axis or "unclear").strip().lower()
    if domain_text in {"criminal", "immigration"}:
        return "coercive_government"
    if domain_text in {"administrative", "environmental", "tax"}:
        return "regulatory_state"
    if domain_text in {"civil_rights", "employment", "first_amendment"}:
        return "rights_or_expression"
    if domain_text in {"bankruptcy", "intellectual_property"}:
        return "commercial_statutory"
    if domain_text in {"federal_courts", "constitutional"} or axis_text in {"procedural", "jurisdictional"}:
        return "court_power_or_procedure"
    if domain_text in {"tribal", "election"}:
        return "sovereignty_or_democracy"
    return "unclear"


def confidence_bucket(value: object) -> str:
    text = str(value or "").strip().lower()
    return text if text in {"low", "medium", "high"} else "unclear"


def derived_features(case: dict, llm_features: dict) -> dict[str, str]:
    first_type = party_type(side_label(case, "first_party"))
    second_type = party_type(side_label(case, "second_party"))
    lower_winner = normalize_side(llm_features.get("llm_lower_court_winner"))
    target_side = requested_action_target_side(
        lower_winner,
        llm_features.get("llm_supreme_court_requested_action"),
    )
    sg_side = participation_side(llm_features.get("llm_sg_participation"))
    amici_side = amicus_side(llm_features.get("llm_amicus_support_direction"))
    return {
        "llm_v2_argument_pattern": argument_pattern(
            llm_features.get("llm_petitioner_argument_theme"),
            llm_features.get("llm_respondent_argument_theme"),
        ),
        "llm_v2_domain_bucket": domain_bucket(
            llm_features.get("llm_primary_legal_domain"),
            llm_features.get("llm_decision_axis"),
        ),
        "llm_v2_first_party_type": first_type,
        "llm_v2_government_side": government_side(first_type, second_type),
        "llm_v2_lower_court_winner": lower_winner,
        "llm_v2_requested_action_target_side": target_side,
        "llm_v2_second_party_type": second_type,
        "llm_v2_sg_side": sg_side,
        "llm_v2_amicus_side": amici_side,
        "llm_v2_sg_amicus_alignment": alignment(sg_side, amici_side),
        "llm_v2_sg_supports_lower_winner": supports_lower_winner(sg_side, lower_winner),
        "llm_v2_amicus_supports_lower_winner": supports_lower_winner(amici_side, lower_winner),
        "llm_v2_sg_supports_requested_action": alignment(sg_side, target_side),
        "llm_v2_amicus_supports_requested_action": alignment(amici_side, target_side),
        "llm_v2_confidence": confidence_bucket(llm_features.get("llm_confidence")),
    }


def read_cases(paths: list[Path]) -> dict[str, dict]:
    cases = {}
    for path in paths:
        for row in read_jsonl(path):
            cases[row["case_id"]] = row
    return cases


def build_rows(cases: dict[str, dict], llm_rows: list[dict]) -> list[dict]:
    rows = []
    for row in llm_rows:
        case = cases.get(row["case_id"])
        if not case:
            continue
        features = derived_features(case, row.get("features", {}))
        rows.append(
            {
                "case_id": row["case_id"],
                "case_name": row.get("case_name", case.get("case_name", "")),
                "feature_schema": "llm_brief_features_v2_derived",
                "features": features,
                "model": row.get("model", "unknown"),
                "notes": {
                    "source_feature_schema": row.get("feature_schema"),
                    "source_notes": row.get("notes", {}),
                },
            }
        )
    rows.sort(key=lambda item: item["case_id"])
    return rows


def build_audit(rows: list[dict]) -> dict:
    distributions = {}
    unusual_requested_target = []
    for row in rows:
        for key, value in row["features"].items():
            distributions.setdefault(key, Counter())[value] += 1
        if row["features"].get("llm_v2_requested_action_target_side") != "first_party":
            unusual_requested_target.append(
                {
                    "case_id": row["case_id"],
                    "case_name": row.get("case_name", ""),
                    "requested_action_target_side": row["features"].get("llm_v2_requested_action_target_side"),
                    "lower_court_winner": row["features"].get("llm_v2_lower_court_winner"),
                }
            )
    return {
        "feature_schema": "llm_brief_features_v2_derived",
        "row_count": len(rows),
        "distributions": {key: dict(counter.most_common()) for key, counter in sorted(distributions.items())},
        "unusual_requested_action_target_count": len(unusual_requested_target),
        "unusual_requested_action_target_examples": unusual_requested_target[:20],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Derive consistency-aware features from compact LLM brief labels.")
    parser.add_argument("--llm-features", type=Path, required=True)
    parser.add_argument("--cases", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--audit-output", type=Path, required=True)
    args = parser.parse_args()

    rows = build_rows(read_cases(args.cases), read_jsonl(args.llm_features))
    write_jsonl(args.output, rows)
    args.audit_output.parent.mkdir(parents=True, exist_ok=True)
    args.audit_output.write_text(json.dumps(build_audit(rows), indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({"audit": str(args.audit_output), "output": str(args.output), "written": len(rows)}, indent=2))


if __name__ == "__main__":
    main()
