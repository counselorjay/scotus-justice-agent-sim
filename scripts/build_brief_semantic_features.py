#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


DOMAIN_PATTERNS = {
    "administrative": ["agency", "administrative procedure act", "apa", "regulation", "rulemaking", "chevron"],
    "bankruptcy": ["bankruptcy", "debtor", "creditor", "chapter 11", "trustee"],
    "civil_rights": ["title vii", "civil rights", "equal protection", "discrimination", "section 1983", "§ 1983"],
    "criminal": ["criminal", "conviction", "sentence", "sentencing", "felony", "habeas", "sixth amendment"],
    "election": ["election", "ballot", "redistricting", "voting rights", "candidate"],
    "employment": ["employee", "employer", "workplace", "labor", "retaliation"],
    "environmental": ["environmental", "clean water act", "clean air act", "epa", "pollution"],
    "federalism": ["state law", "sovereign immunity", "preemption", "federalism", "eleventh amendment"],
    "first_amendment": ["first amendment", "speech", "viewpoint", "religion", "free exercise"],
    "immigration": ["immigration", "removal", "asylum", "noncitizen", "deportation"],
    "jurisdiction": ["jurisdiction", "standing", "venue", "personal jurisdiction", "subject matter jurisdiction"],
    "second_amendment": ["second amendment", "firearm", "gun", "weapon"],
    "tax": ["tax", "irs", "internal revenue", "assessment"],
    "tribal": ["tribe", "tribal", "indian", "indian self-determination"],
}

METHOD_PATTERNS = {
    "clear_statement": ["clear statement", "unmistakably clear", "clear notice"],
    "history_tradition": ["history and tradition", "historical tradition", "founding", "original meaning"],
    "lenity": ["rule of lenity", "lenity"],
    "major_questions": ["major questions", "major question"],
    "ordinary_meaning": ["ordinary meaning", "plain meaning", "textual", "statutory text"],
    "precedent": ["precedent", "stare decisis", "this court held"],
}

POSTURE_PATTERNS = {
    "class_action": ["class action", "class certification"],
    "habeas": ["habeas", "postconviction", "post-conviction"],
    "injunction": ["injunction", "preliminary injunction", "stay"],
    "motion_to_dismiss": ["motion to dismiss", "dismissed the complaint"],
    "removal": ["removal", "removed to federal court"],
    "summary_judgment": ["summary judgment"],
}

REQUEST_PATTERNS = {
    "affirm": ["affirm the judgment", "judgment should be affirmed", "should affirm"],
    "dismiss": ["dismiss the writ", "dismissed as improvidently granted", "should be dismissed"],
    "reverse": ["reverse the judgment", "judgment should be reversed", "should reverse"],
    "vacate": ["vacate the judgment", "judgment should be vacated", "should vacate"],
}

ROLE_WEIGHTS = {
    "cert_petition": 1,
    "merits_brief_petitioner": 3,
    "merits_brief_respondent": 3,
    "reply_brief": 2,
    "amicus_brief": 1,
    "case_document": 1,
}


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def parse_date(value: object):
    text = str(value or "").strip()
    if not text:
        return None
    for fmt in ("%Y-%m-%d", "%b %d %Y", "%B %d, %Y", "%B %d %Y"):
        try:
            return datetime.strptime(text[:10] if fmt == "%Y-%m-%d" else text, fmt).date()
        except ValueError:
            continue
    return None


def read_decision_dates(case_paths: list[Path]) -> dict[str, object]:
    dates = {}
    for path in case_paths:
        for row in read_jsonl(path):
            decision_date = parse_date(row.get("decision_date"))
            if row.get("case_id") and decision_date is not None:
                dates[row["case_id"]] = decision_date
    return dates


def before_decision(row: dict, decision_dates: dict[str, object]) -> bool:
    decision_date = decision_dates.get(row.get("case_id"))
    if decision_date is None:
        return True
    event_date = parse_date(row.get("event_date"))
    if event_date is None:
        return False
    return event_date < decision_date


def count_patterns(text: str, patterns: dict[str, list[str]]) -> Counter:
    counts = Counter()
    lowered = text.lower()
    for label, terms in patterns.items():
        total = 0
        for term in terms:
            total += lowered.count(term)
        if total:
            counts[label] = total
    return counts


def bucket(value: int, cuts: tuple[int, int, int] = (0, 2, 8)) -> str:
    if value <= cuts[0]:
        return "none"
    if value <= cuts[1]:
        return "low"
    if value <= cuts[2]:
        return "medium"
    return "high"


def top_label(counts: Counter, default: str = "unclear") -> str:
    if not counts:
        return default
    top_count = counts.most_common(1)[0][1]
    winners = sorted(label for label, count in counts.items() if count == top_count)
    return winners[0]


def request_label(text: str) -> str:
    counts = count_patterns(text, REQUEST_PATTERNS)
    return top_label(counts)


def extract_questions_presented(text: str) -> str:
    match = re.search(r"questions? presented(.*?)(opinions below|statement|introduction|argument|reasons for granting)", text, re.I | re.S)
    if not match:
        return text[:12000]
    return match.group(1)[:12000]


def feature_values_from_counts(prefix: str, counts: Counter) -> dict[str, str]:
    features = {}
    if counts:
        features[f"{prefix}_top"] = top_label(counts)
    for label, count in sorted(counts.items()):
        features[f"{prefix}_{label}_bucket"] = bucket(count)
    return features


def build_features(manifest_rows: list[dict], decision_dates: dict[str, object], repo_root: Path, max_chars_per_doc: int) -> list[dict]:
    rows_by_case: dict[str, list[dict]] = defaultdict(list)
    for row in manifest_rows:
        if row.get("extract_status") != "ok":
            continue
        if row.get("role") not in ROLE_WEIGHTS:
            continue
        if not before_decision(row, decision_dates):
            continue
        rows_by_case[row["case_id"]].append(row)

    output_rows = []
    for case_id, rows in sorted(rows_by_case.items()):
        domain_counts = Counter()
        method_counts = Counter()
        posture_counts = Counter()
        petitioner_domain_counts = Counter()
        respondent_domain_counts = Counter()
        question_domain_counts = Counter()
        petitioner_text = []
        respondent_text = []
        cert_text = []
        role_counts = Counter()
        total_chars = 0
        sg_mentions = 0
        united_states_mentions = 0

        for row in rows:
            role = row.get("role", "")
            role_counts[role] += 1
            path = repo_root / row.get("text_path", "")
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")[:max_chars_per_doc]
            total_chars += len(text)
            weight = ROLE_WEIGHTS.get(role, 1)
            domains = count_patterns(text, DOMAIN_PATTERNS)
            methods = count_patterns(text, METHOD_PATTERNS)
            postures = count_patterns(text, POSTURE_PATTERNS)
            domain_counts.update({key: value * weight for key, value in domains.items()})
            method_counts.update({key: value * weight for key, value in methods.items()})
            posture_counts.update({key: value * weight for key, value in postures.items()})
            sg_mentions += text.lower().count("solicitor general")
            united_states_mentions += text.lower().count("united states")
            if role in {"cert_petition", "merits_brief_petitioner"}:
                petitioner_text.append(text[:50000])
                petitioner_domain_counts.update(domains)
                question_domain_counts.update(count_patterns(extract_questions_presented(text), DOMAIN_PATTERNS))
                if role == "cert_petition":
                    cert_text.append(text[:50000])
            elif role == "merits_brief_respondent":
                respondent_text.append(text[:50000])
                respondent_domain_counts.update(domains)

        combined_petitioner = "\n".join(petitioner_text)
        combined_respondent = "\n".join(respondent_text)
        features = {
            "brief_semantic_text_volume_bucket": bucket(total_chars, (0, 100_000, 750_000)),
            "brief_semantic_uses_predecision_filter": "true" if case_id in decision_dates else "false",
            "cert_petition_request": request_label("\n".join(cert_text)),
            "petitioner_merits_request": request_label(combined_petitioner),
            "respondent_merits_request": request_label(combined_respondent),
            "sg_mentions_bucket": bucket(sg_mentions),
            "united_states_mentions_bucket": bucket(united_states_mentions, (0, 10, 50)),
        }
        if role_counts:
            features["brief_semantic_role_top"] = top_label(role_counts)
        features.update(feature_values_from_counts("brief_domain", domain_counts))
        features.update(feature_values_from_counts("brief_method", method_counts))
        features.update(feature_values_from_counts("brief_posture", posture_counts))
        if petitioner_domain_counts:
            features["petitioner_domain_top"] = top_label(petitioner_domain_counts)
        if respondent_domain_counts:
            features["respondent_domain_top"] = top_label(respondent_domain_counts)
        if question_domain_counts:
            features["question_presented_domain_top"] = top_label(question_domain_counts)
        output_rows.append(
            {
                "case_id": case_id,
                "case_name": rows[0].get("case_name", ""),
                "feature_schema": "brief_semantic_features_v1",
                "features": features,
                "model": "rule_based_predecision_brief_semantic_features",
                "source_rows": len(rows),
            }
        )
    return output_rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Build rule-based semantic features from official pre-decision SCOTUS brief text.")
    parser.add_argument("--text-manifest", type=Path, required=True)
    parser.add_argument("--cases", type=Path, action="append", required=True)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--max-chars-per-doc", type=int, default=150000)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = build_features(
        read_jsonl(args.text_manifest),
        read_decision_dates(args.cases),
        args.repo_root,
        args.max_chars_per_doc,
    )
    write_jsonl(args.output, rows)
    print(json.dumps({"output": str(args.output), "rows": len(rows)}, indent=2))


if __name__ == "__main__":
    main()
