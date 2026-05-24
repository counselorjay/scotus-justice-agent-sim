from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Iterable

from scotus_sim.evaluation import read_jsonl, write_jsonl


FEDERAL_MARKERS = {
    "attorney general",
    "bia",
    "bondi",
    "biden",
    "department",
    "epa",
    "fbi",
    "federal bureau",
    "garland",
    "irs",
    "nlrb",
    "sec",
    "social security",
    "trump",
    "united states",
    "usda",
}
STATE_MARKERS = {"alabama", "california", "colorado", "florida", "louisiana", "mississippi", "new jersey", "oklahoma", "texas", "wisconsin"}
LOCAL_MARKERS = {"city", "county", "school board", "town", "village"}
BUSINESS_MARKERS = {" inc", " llc", " corp", " corporation", " company", " co.", "bank", "bell", "auto parts", "resources"}
NONPROFIT_MARKERS = {"association", "center", "foundation", "institute", "project", "union"}


def clean_token(value: object) -> str:
    return str(value or "").strip().lower().replace(" ", "_").replace("-", "_")


def text_blob(case: dict) -> str:
    fields = [
        case.get("case_name", ""),
        case.get("facts", ""),
        case.get("question", ""),
        case.get("legal_text", ""),
        case.get("precedents", ""),
        " ".join(str(tag) for tag in case.get("issue_tags", [])),
    ]
    return " ".join(str(field) for field in fields).lower()


def side_label(case: dict, side: str) -> str:
    labels = case.get("side_labels") or {}
    if isinstance(labels, dict) and labels.get(side):
        return str(labels[side])
    name = str(case.get("case_name", ""))
    if " v. " in name:
        first, second = name.split(" v. ", 1)
    elif " v " in name:
        first, second = name.split(" v ", 1)
    else:
        first, second = name, ""
    return first if side == "first_party" else second


def party_type(name: str) -> str:
    text = name.lower()
    if any(marker in text for marker in FEDERAL_MARKERS):
        return "federal_government"
    if any(marker in text for marker in LOCAL_MARKERS):
        return "local_government"
    if any(marker in text for marker in STATE_MARKERS):
        return "state"
    if any(marker in text for marker in BUSINESS_MARKERS):
        return "business"
    if any(marker in text for marker in NONPROFIT_MARKERS):
        return "nonprofit"
    if text.strip():
        return "individual"
    return "unclear"


def lower_court_features(case: dict) -> dict[str, str]:
    raw = case.get("lower_court_history")
    if isinstance(raw, dict):
        name = str(raw.get("name", ""))
        identifier = str(raw.get("ID", "")).strip()
    else:
        name = str(raw or "")
        identifier = ""
    text = name.lower()
    features = {
        "lower_court_name": clean_token(name)[:120] if name else "unclear",
        "lower_court_id": identifier if identifier else "unclear",
    }
    circuit_match = re.search(r"([a-z]+|district of columbia|federal) circuit", text)
    if circuit_match:
        features["lower_court_family"] = "federal_circuit"
        features["lower_court_circuit"] = clean_token(circuit_match.group(1))
    elif "supreme court" in text:
        features["lower_court_family"] = "state_supreme_court"
        features["lower_court_circuit"] = "none"
    elif text:
        features["lower_court_family"] = "other"
        features["lower_court_circuit"] = "none"
    else:
        features["lower_court_family"] = "unclear"
        features["lower_court_circuit"] = "unclear"
    return features


def procedural_vehicle(case: dict) -> str:
    text = text_blob(case)
    if any(term in text for term in ["habeas", "postconviction", "post-conviction", "death penalty"]):
        return "habeas_postconviction"
    if any(term in text for term in ["preliminary injunction", "injunction", "stay"]):
        return "injunction"
    if any(term in text for term in ["standing", "jurisdiction", "immunity", "sovereign immunity"]):
        return "jurisdiction_or_immunity"
    if any(term in text for term in ["remove", "remand", "venue"]):
        return "removal_remand"
    if any(term in text for term in ["agency", "administrative", "defer", "arbitrary", "regulation", "bia"]):
        return "agency_review"
    if any(term in text for term in ["sentence", "sentencing", "criminal", "conviction", "restitution"]):
        return "criminal_merits"
    if any(term in text for term in ["damages", "liability", "title vii", "civil rights"]):
        return "civil_merits"
    return "merits_review"


def legal_axis(case: dict) -> str:
    text = text_blob(case)
    if any(term in text for term in ["constitution", "amendment", "article ii", "article iii", "first amendment", "fourteenth amendment"]):
        return "constitutional"
    if any(term in text for term in ["regulation", "agency", "administrative", "deference"]):
        return "regulatory"
    if any(term in text for term in [" act", "u.s.c", "usc", "statute", "statutory", "title vii", "section "]):
        return "statutory"
    if any(term in text for term in ["tort", "common law"]):
        return "common_law"
    return "unclear"


def government_side(first_type: str, second_type: str) -> str:
    first = first_type in {"federal_government", "state", "local_government"}
    second = second_type in {"federal_government", "state", "local_government"}
    if first and second:
        return "both"
    if first:
        return "first_party"
    if second:
        return "second_party"
    return "neither"


def precedent_features(case: dict) -> dict[str, object]:
    precedents = str(case.get("precedents") or "").strip()
    if not precedents or precedents.lower().startswith("not provided"):
        return {"precedents_available": "false", "precedent_count_bucket": "zero"}
    parts = [part.strip() for part in re.split(r";|,", precedents) if part.strip()]
    if len(parts) >= 5:
        bucket = "many"
    elif len(parts) >= 2:
        bucket = "some"
    else:
        bucket = "one"
    return {"precedents_available": "true", "precedent_count_bucket": bucket}


def complexity_features(case: dict) -> dict[str, str]:
    question = str(case.get("question") or "")
    tags = [tag for tag in case.get("issue_tags", []) if not str(tag).startswith("unseen-")]
    question_count = max(1, len(re.findall(r"\\?", question)) or len(re.findall(r"\\b[0-9]+\\.", question)))
    if question_count >= 3:
        question_bucket = "many_questions"
    elif question_count == 2:
        question_bucket = "two_questions"
    else:
        question_bucket = "one_question"
    if len(tags) >= 6:
        tag_bucket = "many_issue_tags"
    elif len(tags) >= 3:
        tag_bucket = "some_issue_tags"
    else:
        tag_bucket = "few_issue_tags"
    return {"question_count_bucket": question_bucket, "issue_tag_count_bucket": tag_bucket}


def consensus_proxy(case: dict) -> str:
    text = text_blob(case)
    technical_terms = ["bankruptcy", "tax", "jurisdiction", "venue", "remand", "statutory", "administrative", "agency"]
    ideological_terms = ["abortion", "religion", "firearm", "election", "race", "speech", "presidential", "immigration"]
    technical = sum(term in text for term in technical_terms)
    ideological = sum(term in text for term in ideological_terms)
    if technical >= 2 and ideological == 0:
        return "higher_consensus"
    if ideological >= 1:
        return "lower_consensus"
    return "unclear"


def module_features(case: dict) -> dict[str, object]:
    first_type = party_type(side_label(case, "first_party"))
    second_type = party_type(side_label(case, "second_party"))
    features: dict[str, object] = {
        "first_party_type_det": first_type,
        "second_party_type_det": second_type,
        "government_side_det": government_side(first_type, second_type),
        "procedural_vehicle_det": procedural_vehicle(case),
        "legal_axis_det": legal_axis(case),
        "consensus_proxy_det": consensus_proxy(case),
    }
    features.update(lower_court_features(case))
    features.update(precedent_features(case))
    features.update(complexity_features(case))
    return features


def rows_for_cases(cases: Iterable[dict]) -> list[dict]:
    rows = []
    for case in cases:
        rows.append(
            {
                "case_id": case["case_id"],
                "case_name": case.get("case_name", ""),
                "decision_date": case.get("decision_date", ""),
                "feature_schema": "deterministic_case_modules_v1",
                "model": "deterministic_rules",
                "features": module_features(case),
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract deterministic pre-decision case modules.")
    parser.add_argument("--cases", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    seen = set()
    cases = []
    for path in args.cases:
        for case in read_jsonl(path):
            if case["case_id"] in seen:
                continue
            seen.add(case["case_id"])
            cases.append(case)
    rows = rows_for_cases(cases)
    write_jsonl(args.output, rows)
    print(json.dumps({"output": str(args.output), "written": len(rows)}, indent=2))


if __name__ == "__main__":
    main()
