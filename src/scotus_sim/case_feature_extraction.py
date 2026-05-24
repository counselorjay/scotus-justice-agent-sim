from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from scotus_sim.evaluation import read_jsonl
from scotus_sim.ollama_client import DEFAULT_OLLAMA_URL, OllamaClient

FEATURE_KEYS = [
    "primary_doctrine",
    "procedural_posture",
    "decision_axis",
    "relief_posture",
    "first_party_type",
    "second_party_type",
    "government_side",
    "lower_court_direction",
    "textual_axis",
    "rights_claimant_side",
    "case_flags",
]

ALLOWED_SCALAR_VALUES = {
    "procedural_posture": {
        "merits_review",
        "jurisdiction",
        "removal_remand",
        "injunction",
        "habeas_postconviction",
        "agency_review",
        "immunity",
        "other",
    },
    "relief_posture": {
        "affirm",
        "reverse",
        "vacate_remand",
        "prospective_relief",
        "damages",
        "enforcement_block",
        "other",
    },
    "first_party_type": {"individual", "business", "nonprofit", "state", "federal_government", "local_government", "agency", "other"},
    "second_party_type": {"individual", "business", "nonprofit", "state", "federal_government", "local_government", "agency", "other"},
    "government_side": {"first_party", "second_party", "both", "neither", "unclear"},
    "lower_court_direction": {"first_party_won_below", "second_party_won_below", "mixed", "unclear"},
    "textual_axis": {"constitutional", "statutory", "regulatory", "common_law", "mixed", "unclear"},
    "rights_claimant_side": {"first_party", "second_party", "both", "neither", "unclear"},
}

ALLOWED_FLAGS = {
    "administrative_law",
    "civil_procedure",
    "criminal_procedure",
    "federalism",
    "first_amendment",
    "immigration",
    "state_sovereignty",
    "statutory_interpretation",
    "separation_of_powers",
    "standing_or_reviewability",
    "remedial_posture",
    "business_regulation",
    "death_penalty",
    "tax_or_finance",
}


def case_prompt(case: dict) -> str:
    side_labels = case.get("side_labels", {})
    return f"""
You are extracting pre-decision structured features for a Supreme Court forecasting benchmark.

Use only the case packet below. Do not infer from any post-decision opinion or outcome.
Return one compact JSON object only. No markdown.

Allowed fields:
- primary_doctrine: short lowercase phrase
- procedural_posture: one of {sorted(ALLOWED_SCALAR_VALUES["procedural_posture"])}
- decision_axis: short lowercase phrase describing the legal hinge
- relief_posture: one of {sorted(ALLOWED_SCALAR_VALUES["relief_posture"])}
- first_party_type: one of {sorted(ALLOWED_SCALAR_VALUES["first_party_type"])}
- second_party_type: one of {sorted(ALLOWED_SCALAR_VALUES["second_party_type"])}
- government_side: one of {sorted(ALLOWED_SCALAR_VALUES["government_side"])}
- lower_court_direction: one of {sorted(ALLOWED_SCALAR_VALUES["lower_court_direction"])}
- textual_axis: one of {sorted(ALLOWED_SCALAR_VALUES["textual_axis"])}
- rights_claimant_side: one of {sorted(ALLOWED_SCALAR_VALUES["rights_claimant_side"])}
- case_flags: array using only values from {sorted(ALLOWED_FLAGS)}

Case id: {case.get("case_id", "")}
Case name: {case.get("case_name", "")}
Decision date: {case.get("decision_date", "")}
Issue tags: {case.get("issue_tags", [])}
First party: {side_labels.get("first_party", "first_party")}
Second party: {side_labels.get("second_party", "second_party")}
Question: {case.get("question", "")}
Facts: {case.get("facts", "")}
Legal text: {case.get("legal_text", "")}
Lower court history: {case.get("lower_court_history", "")}
Precedents: {case.get("precedents", "")}
""".strip()


def extract_json_object(text: str) -> dict[str, Any]:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = stripped.strip("`")
        if stripped.startswith("json"):
            stripped = stripped[4:].strip()
    try:
        value = json.loads(stripped)
    except json.JSONDecodeError:
        start = stripped.find("{")
        end = stripped.rfind("}")
        if start < 0 or end < start:
            raise
        value = json.loads(stripped[start : end + 1])
    if not isinstance(value, dict):
        raise ValueError("Feature extraction response must be a JSON object.")
    return value


def normalize_scalar(key: str, value: object) -> str:
    text = str(value or "").strip().lower().replace(" ", "_").replace("-", "_")
    allowed = ALLOWED_SCALAR_VALUES.get(key)
    if allowed is None:
        return text[:80] if text else "unclear"
    return text if text in allowed else "unclear"


def normalize_features(raw: dict[str, Any], case: dict, model: str) -> dict:
    features = {}
    for key in FEATURE_KEYS:
        if key == "case_flags":
            values = raw.get(key, [])
            if not isinstance(values, list):
                values = [values]
            flags = []
            for value in values:
                flag = str(value).strip().lower().replace(" ", "_").replace("-", "_")
                if flag in ALLOWED_FLAGS and flag not in flags:
                    flags.append(flag)
            features[key] = flags
        else:
            features[key] = normalize_scalar(key, raw.get(key))
    return {
        "case_id": case["case_id"],
        "case_name": case.get("case_name", ""),
        "decision_date": case.get("decision_date", ""),
        "feature_schema": "case_characterization_features_v1",
        "model": model,
        "features": features,
    }


def existing_case_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {row["case_id"] for row in read_jsonl(path)}


def append_jsonl(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract pre-decision structured case features with a local LLM.")
    parser.add_argument("--cases", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL)
    parser.add_argument("--model", default="qwen3.6:35b")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    client = OllamaClient(args.ollama_url)
    seen = existing_case_ids(args.output) if args.resume else set()
    cases = []
    seen_input = set()
    for path in args.cases:
        for case in read_jsonl(path):
            if case["case_id"] in seen_input:
                continue
            seen_input.add(case["case_id"])
            cases.append(case)
    written = 0
    for case in cases:
        if case["case_id"] in seen:
            continue
        if args.limit is not None and written >= args.limit:
            break
        response = client.generate(
            case_prompt(case),
            model=args.model,
            temperature=args.temperature,
            seed=args.seed,
        )
        features = normalize_features(extract_json_object(response), case, args.model)
        append_jsonl(args.output, features)
        written += 1
        print(f"Wrote features for {case['case_id']}", flush=True)
    print(json.dumps({"output": str(args.output), "written": written, "total_input_cases": len(cases)}, indent=2))


if __name__ == "__main__":
    main()
