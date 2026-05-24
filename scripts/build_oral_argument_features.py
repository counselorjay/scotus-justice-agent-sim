#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


JUSTICE_SPEAKERS = {
    "amy_coney_barrett": ["justice barrett"],
    "brett_kavanaugh": ["justice kavanaugh"],
    "clarence_thomas": ["justice thomas"],
    "elena_kagan": ["justice kagan"],
    "john_roberts": ["chief justice roberts", "justice roberts"],
    "ketanji_brown_jackson": ["justice jackson"],
    "neil_gorsuch": ["justice gorsuch"],
    "samuel_alito": ["justice alito"],
    "sonia_sotomayor": ["justice sotomayor"],
}

IDEOLOGY_GROUPS = {
    "conservative_question_count": [
        "john_roberts",
        "clarence_thomas",
        "samuel_alito",
        "neil_gorsuch",
        "brett_kavanaugh",
        "amy_coney_barrett",
    ],
    "liberal_question_count": ["sonia_sotomayor", "elena_kagan", "ketanji_brown_jackson"],
}

SKEPTICISM_TERMS = [
    "but",
    "however",
    "why",
    "how do you",
    "isn't",
    "doesn't",
    "wouldn't",
    "aren't",
    "problem",
    "concern",
    "difficult",
    "limiting principle",
]

ADVOCATE_SIDE_PATTERN = re.compile(
    r"(?:ORAL|REBUTTAL)\s+ARGUMENT\s+OF\s+.*?\s+ON\s+BEHALF\s+OF\s+THE\s+"
    r"(PETITIONER|PETITIONERS|RESPONDENT|RESPONDENTS|APPELLANT|APPELLANTS|APPELLEE|APPELLEES|UNITED STATES|FEDERAL RESPONDENT|STATE)",
    flags=re.IGNORECASE,
)
SPEAKER_BOUNDARY_PATTERN = re.compile(
    r"\b(?:CHIEF JUSTICE|JUSTICE|MR\.|MS\.|MRS\.|GENERAL|PROFESSOR)\s+[A-Z][A-Z'-]*\s*:",
    flags=re.IGNORECASE,
)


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
    for fmt in ("%Y-%m-%d", "%m/%d/%y", "%b %d %Y", "%B %d, %Y", "%B %d %Y"):
        try:
            return datetime.strptime(text[:10] if fmt == "%Y-%m-%d" else text, fmt).date()
        except ValueError:
            continue
    return None


def before_decision(row: dict) -> bool:
    decision_date = parse_date(row.get("decision_date"))
    argument_date = parse_date(row.get("argument_date"))
    if decision_date is None or argument_date is None:
        return True
    return argument_date < decision_date


def bucket(value: int, cuts: tuple[int, int, int], labels: tuple[str, str, str, str] = ("none", "low", "medium", "high")) -> str:
    if value <= cuts[0]:
        return labels[0]
    if value <= cuts[1]:
        return labels[1]
    if value <= cuts[2]:
        return labels[2]
    return labels[3]


def signed_bucket(value: int) -> str:
    if value <= -20:
        return "respondent_much_more"
    if value <= -5:
        return "respondent_more"
    if value < 5:
        return "balanced"
    if value < 20:
        return "petitioner_more"
    return "petitioner_much_more"


def compact_text(text: str) -> str:
    return " ".join(str(text or "").split())


def speaker_turns(text: str) -> Counter:
    normalized = text.lower()
    counts = Counter()
    for justice, names in JUSTICE_SPEAKERS.items():
        for name in names:
            counts[justice] += len(re.findall(rf"\b{re.escape(name)}\s*:", normalized))
    counts["advocate"] = len(re.findall(r"\b(mr|ms|mrs|miss|general|professor)\.\s+[a-z][a-z'-]+\s*:", normalized))
    return counts


def justice_question_marks(text: str) -> Counter:
    counts = Counter()
    normalized = text.lower()
    for justice, names in JUSTICE_SPEAKERS.items():
        for name in names:
            pattern = rf"\b{re.escape(name)}\s*:(.*?)(?=\b(?:chief justice|justice|mr\.|ms\.|mrs\.|general|professor)\s+[a-z][a-z'-]*\s*:|$)"
            for match in re.finditer(pattern, normalized, flags=re.DOTALL):
                counts[justice] += match.group(1).count("?")
    return counts


def normalize_advocate_side(raw_side: str) -> str:
    side = str(raw_side or "").lower()
    if "petitioner" in side or "appellant" in side:
        return "petitioner"
    if "respondent" in side or "appellee" in side or side in {"state", "united states"}:
        return "respondent"
    return "other"


def advocate_sections(text: str) -> list[tuple[int, int, str]]:
    matches = list(ADVOCATE_SIDE_PATTERN.finditer(text))
    sections = []
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        sections.append((start, end, normalize_advocate_side(match.group(1))))
    return sections


def justice_question_marks_by_side(text: str) -> dict[str, Counter]:
    by_side: dict[str, Counter] = defaultdict(Counter)
    for start, end, side in advocate_sections(text):
        section = text[start:end].lower()
        for justice, names in JUSTICE_SPEAKERS.items():
            for name in names:
                pattern = rf"\b{re.escape(name)}\s*:(.*?)(?={SPEAKER_BOUNDARY_PATTERN.pattern}|$)"
                for match in re.finditer(pattern, section, flags=re.DOTALL | re.IGNORECASE):
                    by_side[side][justice] += match.group(1).count("?")
    return by_side


def justice_skepticism_by_side(text: str) -> dict[str, Counter]:
    by_side: dict[str, Counter] = defaultdict(Counter)
    for start, end, side in advocate_sections(text):
        section = text[start:end].lower()
        for justice, names in JUSTICE_SPEAKERS.items():
            for name in names:
                pattern = rf"\b{re.escape(name)}\s*:(.*?)(?={SPEAKER_BOUNDARY_PATTERN.pattern}|$)"
                for match in re.finditer(pattern, section, flags=re.DOTALL | re.IGNORECASE):
                    turn = match.group(1)
                    by_side[side][justice] += sum(turn.count(term) for term in SKEPTICISM_TERMS)
    return by_side


def skepticism_mentions(text: str) -> int:
    normalized = text.lower()
    return sum(normalized.count(term) for term in SKEPTICISM_TERMS)


def build_features(rows: list[dict]) -> list[dict]:
    by_case: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        case_id = row.get("case_id")
        if not case_id or not before_decision(row):
            continue
        by_case[case_id].append(row)

    output = []
    for case_id, case_rows in sorted(by_case.items()):
        texts = []
        for row in case_rows:
            text_path = row.get("text_path")
            if text_path and Path(text_path).exists():
                texts.append(Path(text_path).read_text(encoding="utf-8", errors="ignore"))
        text = compact_text("\n".join(texts))
        turn_counts = speaker_turns(text)
        question_counts = justice_question_marks(text)
        side_question_counts = justice_question_marks_by_side(text)
        side_skepticism_counts = justice_skepticism_by_side(text)
        group_counts = {
            name: sum(question_counts[justice] for justice in justices)
            for name, justices in IDEOLOGY_GROUPS.items()
        }
        total_justice_questions = sum(question_counts.values())
        petitioner_questions = sum(side_question_counts["petitioner"].values())
        respondent_questions = sum(side_question_counts["respondent"].values())
        petitioner_skepticism = sum(side_skepticism_counts["petitioner"].values())
        respondent_skepticism = sum(side_skepticism_counts["respondent"].values())
        features = {
            "oral_argument_available": "true" if text else "false",
            "oral_argument_advocate_side_sections_bucket": bucket(len(advocate_sections(text)), (0, 1, 2)),
            "oral_argument_count_bucket": bucket(len(case_rows), (0, 1, 2)),
            "oral_argument_text_volume_bucket": bucket(len(text), (0, 50_000, 120_000)),
            "oral_argument_total_question_bucket": bucket(total_justice_questions, (0, 20, 80)),
            "oral_argument_advocate_turn_bucket": bucket(turn_counts["advocate"], (0, 30, 90)),
            "oral_argument_skepticism_term_bucket": bucket(skepticism_mentions(text), (0, 100, 250)),
            "oral_argument_petitioner_pressure_bucket": bucket(petitioner_questions, (0, 10, 40)),
            "oral_argument_respondent_pressure_bucket": bucket(respondent_questions, (0, 10, 40)),
            "oral_argument_side_pressure_balance": signed_bucket(petitioner_questions - respondent_questions),
            "oral_argument_petitioner_skepticism_bucket": bucket(petitioner_skepticism, (0, 25, 80)),
            "oral_argument_respondent_skepticism_bucket": bucket(respondent_skepticism, (0, 25, 80)),
            "oral_argument_side_skepticism_balance": signed_bucket(petitioner_skepticism - respondent_skepticism),
            "uses_official_oral_argument_transcript": "true",
            "uses_predecision_oral_argument_filter": "true",
        }
        for justice in sorted(JUSTICE_SPEAKERS):
            features[f"oral_argument_{justice}_question_bucket"] = bucket(question_counts[justice], (0, 3, 12))
            features[f"oral_argument_{justice}_turn_bucket"] = bucket(turn_counts[justice], (0, 3, 12))
            features[f"oral_argument_{justice}_petitioner_pressure_bucket"] = bucket(
                side_question_counts["petitioner"][justice], (0, 2, 8)
            )
            features[f"oral_argument_{justice}_respondent_pressure_bucket"] = bucket(
                side_question_counts["respondent"][justice], (0, 2, 8)
            )
            features[f"oral_argument_{justice}_side_pressure_balance"] = signed_bucket(
                side_question_counts["petitioner"][justice] - side_question_counts["respondent"][justice]
            )
        for name, count in group_counts.items():
            features[f"oral_argument_{name}_bucket"] = bucket(count, (0, 10, 40))
        for name, justices in IDEOLOGY_GROUPS.items():
            group = name.removesuffix("_question_count")
            petitioner_count = sum(side_question_counts["petitioner"][justice] for justice in justices)
            respondent_count = sum(side_question_counts["respondent"][justice] for justice in justices)
            features[f"oral_argument_{group}_petitioner_pressure_bucket"] = bucket(petitioner_count, (0, 5, 20))
            features[f"oral_argument_{group}_respondent_pressure_bucket"] = bucket(respondent_count, (0, 5, 20))
            features[f"oral_argument_{group}_side_pressure_balance"] = signed_bucket(petitioner_count - respondent_count)
        first = case_rows[0]
        output.append(
            {
                "argument_dates": sorted({row.get("argument_date", "") for row in case_rows if row.get("argument_date")}),
                "case_id": case_id,
                "case_name": first.get("case_name", ""),
                "docket_number": first.get("docket_number", ""),
                "feature_schema": "oral_argument_features_v2",
                "features": features,
                "model": "official_scotus_oral_argument_transcript_features",
                "source": "supremecourt.gov",
                "transcript_count": len(case_rows),
            }
        )
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Build structured features from official SCOTUS oral argument transcripts.")
    parser.add_argument("--transcripts", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = build_features(read_jsonl(args.transcripts))
    write_jsonl(args.output, rows)
    print(json.dumps({"output": str(args.output), "rows": len(rows)}, indent=2))


if __name__ == "__main__":
    main()
