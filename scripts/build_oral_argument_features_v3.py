#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_oral_argument_features import (
    IDEOLOGY_GROUPS,
    JUSTICE_SPEAKERS,
    SKEPTICISM_TERMS,
    before_decision,
    bucket,
    compact_text,
    read_jsonl,
    signed_bucket,
    write_jsonl,
)


SPEAKER_PATTERN = re.compile(
    r"\b((?:CHIEF JUSTICE|JUSTICE|MR\.|MS\.|MRS\.|GENERAL|PROFESSOR)\s+[A-Z][A-Z'-]*)\s*:",
    flags=re.IGNORECASE,
)
ARGUMENT_HEADING_PATTERN = re.compile(
    r"\b(?:ORAL|REBUTTAL)\s+ARGUMENT\s+OF\s+.*?\s+ON\s+BEHALF\s+OF\s+THE\s+"
    r"(?P<side_text>.*?)(?=\s+(?:CHIEF JUSTICE|JUSTICE|MR\.|MS\.|MRS\.|GENERAL|PROFESSOR)\s+[A-Z][A-Z'-]*\s*:)",
    flags=re.IGNORECASE | re.DOTALL,
)


def normalize_side_text(side_text: str) -> str:
    text = " ".join(str(side_text or "").lower().split())
    if "supporting the petitioner" in text or "supporting petitioners" in text:
        return "petitioner"
    if "supporting the respondent" in text or "supporting respondents" in text:
        return "respondent"
    if "petitioner" in text or "appellant" in text:
        return "petitioner"
    if "respondent" in text or "appellee" in text:
        return "respondent"
    return "other"


def argument_sections(text: str) -> list[dict]:
    matches = list(ARGUMENT_HEADING_PATTERN.finditer(text))
    sections = []
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        sections.append(
            {
                "end": end,
                "side": normalize_side_text(match.group("side_text")),
                "side_text": compact_text(match.group("side_text")),
                "start": start,
            }
        )
    return sections


def speaker_slug(speaker: str) -> str:
    normalized = str(speaker or "").lower()
    for justice, names in JUSTICE_SPEAKERS.items():
        if any(name in normalized for name in names):
            return justice
    if re.search(r"\b(?:mr\.|ms\.|mrs\.|general|professor)\b", normalized):
        return "advocate"
    return "other"


def speaker_events(text: str, start: int, end: int) -> list[dict]:
    section = text[start:end]
    matches = list(SPEAKER_PATTERN.finditer(section))
    events = []
    for index, match in enumerate(matches):
        turn_start = match.end()
        turn_end = matches[index + 1].start() if index + 1 < len(matches) else len(section)
        speaker = match.group(1)
        turn = section[turn_start:turn_end]
        events.append(
            {
                "speaker": speaker,
                "speaker_slug": speaker_slug(speaker),
                "text": turn,
            }
        )
    return events


def skepticism_count(text: str) -> int:
    normalized = str(text or "").lower()
    return sum(normalized.count(term) for term in SKEPTICISM_TERMS)


def word_count(text: str) -> int:
    return len(re.findall(r"\b[a-zA-Z][a-zA-Z'-]*\b", str(text or "")))


def section_metrics(text: str) -> dict:
    metrics = {
        "advocate_words_by_side": Counter(),
        "justice_questions_by_side": defaultdict(Counter),
        "justice_skepticism_by_side": defaultdict(Counter),
        "justice_words_by_side": defaultdict(Counter),
        "sections_by_side": Counter(),
        "speaker_events": 0,
    }
    for section in argument_sections(text):
        side = section["side"]
        metrics["sections_by_side"][side] += 1
        for event in speaker_events(text, section["start"], section["end"]):
            metrics["speaker_events"] += 1
            speaker = event["speaker_slug"]
            if speaker == "advocate":
                metrics["advocate_words_by_side"][side] += word_count(event["text"])
            elif speaker in JUSTICE_SPEAKERS:
                metrics["justice_questions_by_side"][side][speaker] += event["text"].count("?")
                metrics["justice_skepticism_by_side"][side][speaker] += skepticism_count(event["text"])
                metrics["justice_words_by_side"][side][speaker] += word_count(event["text"])
    return metrics


def density_bucket(numerator: int, denominator: int) -> str:
    if denominator <= 0:
        return "none"
    per_thousand = numerator * 1000 / denominator
    if per_thousand <= 1:
        return "low"
    if per_thousand <= 4:
        return "medium"
    return "high"


def build_features(rows: list[dict], *, limit_cases: int | None = None) -> list[dict]:
    by_case: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        case_id = row.get("case_id")
        if not case_id or not before_decision(row):
            continue
        by_case[case_id].append(row)

    output = []
    for case_id, case_rows in sorted(by_case.items()):
        if limit_cases is not None and len(output) >= limit_cases:
            break
        texts = []
        for row in case_rows:
            text_path = row.get("text_path")
            if text_path and Path(text_path).exists():
                texts.append(Path(text_path).read_text(encoding="utf-8", errors="ignore"))
        text = compact_text("\n".join(texts))
        metrics = section_metrics(text)
        petitioner_questions = sum(metrics["justice_questions_by_side"]["petitioner"].values())
        respondent_questions = sum(metrics["justice_questions_by_side"]["respondent"].values())
        petitioner_skepticism = sum(metrics["justice_skepticism_by_side"]["petitioner"].values())
        respondent_skepticism = sum(metrics["justice_skepticism_by_side"]["respondent"].values())
        petitioner_advocate_words = metrics["advocate_words_by_side"]["petitioner"]
        respondent_advocate_words = metrics["advocate_words_by_side"]["respondent"]
        features = {
            "oral_argument_advocate_word_balance": signed_bucket(petitioner_advocate_words - respondent_advocate_words),
            "oral_argument_petitioner_advocate_words_bucket": bucket(petitioner_advocate_words, (0, 3000, 7000)),
            "oral_argument_petitioner_pressure_density": density_bucket(petitioner_questions, petitioner_advocate_words),
            "oral_argument_petitioner_skepticism_density": density_bucket(petitioner_skepticism, petitioner_advocate_words),
            "oral_argument_respondent_advocate_words_bucket": bucket(respondent_advocate_words, (0, 3000, 7000)),
            "oral_argument_respondent_pressure_density": density_bucket(respondent_questions, respondent_advocate_words),
            "oral_argument_respondent_skepticism_density": density_bucket(respondent_skepticism, respondent_advocate_words),
            "oral_argument_rich_parser_available": "true" if text else "false",
            "oral_argument_section_balance": signed_bucket(
                metrics["sections_by_side"]["petitioner"] - metrics["sections_by_side"]["respondent"]
            ),
            "oral_argument_speaker_event_bucket": bucket(metrics["speaker_events"], (0, 40, 100)),
            "oral_argument_v3_side_parser": "deterministic",
            "uses_official_oral_argument_transcript": "true",
            "uses_predecision_oral_argument_filter": "true",
        }
        for justice in sorted(JUSTICE_SPEAKERS):
            petitioner_jq = metrics["justice_questions_by_side"]["petitioner"][justice]
            respondent_jq = metrics["justice_questions_by_side"]["respondent"][justice]
            petitioner_js = metrics["justice_skepticism_by_side"]["petitioner"][justice]
            respondent_js = metrics["justice_skepticism_by_side"]["respondent"][justice]
            features[f"oral_argument_{justice}_petitioner_question_density"] = density_bucket(
                petitioner_jq,
                petitioner_advocate_words,
            )
            features[f"oral_argument_{justice}_respondent_question_density"] = density_bucket(
                respondent_jq,
                respondent_advocate_words,
            )
            features[f"oral_argument_{justice}_side_question_balance"] = signed_bucket(petitioner_jq - respondent_jq)
            features[f"oral_argument_{justice}_side_skepticism_balance"] = signed_bucket(petitioner_js - respondent_js)
            features[f"oral_argument_{justice}_skepticism_density_to_petitioner"] = density_bucket(
                petitioner_js,
                petitioner_advocate_words,
            )
            features[f"oral_argument_{justice}_skepticism_density_to_respondent"] = density_bucket(
                respondent_js,
                respondent_advocate_words,
            )
        for group, justices in IDEOLOGY_GROUPS.items():
            label = group.removesuffix("_question_count")
            petitioner_group_q = sum(metrics["justice_questions_by_side"]["petitioner"][justice] for justice in justices)
            respondent_group_q = sum(metrics["justice_questions_by_side"]["respondent"][justice] for justice in justices)
            petitioner_group_s = sum(metrics["justice_skepticism_by_side"]["petitioner"][justice] for justice in justices)
            respondent_group_s = sum(metrics["justice_skepticism_by_side"]["respondent"][justice] for justice in justices)
            features[f"oral_argument_{label}_question_density_to_petitioner"] = density_bucket(
                petitioner_group_q,
                petitioner_advocate_words,
            )
            features[f"oral_argument_{label}_question_density_to_respondent"] = density_bucket(
                respondent_group_q,
                respondent_advocate_words,
            )
            features[f"oral_argument_{label}_skepticism_density_to_petitioner"] = density_bucket(
                petitioner_group_s,
                petitioner_advocate_words,
            )
            features[f"oral_argument_{label}_skepticism_density_to_respondent"] = density_bucket(
                respondent_group_s,
                respondent_advocate_words,
            )
            features[f"oral_argument_{label}_side_skepticism_balance"] = signed_bucket(
                petitioner_group_s - respondent_group_s
            )
        first = case_rows[0]
        output.append(
            {
                "argument_dates": sorted({row.get("argument_date", "") for row in case_rows if row.get("argument_date")}),
                "case_id": case_id,
                "case_name": first.get("case_name", ""),
                "docket_number": first.get("docket_number", ""),
                "feature_schema": "oral_argument_features_v3_rich_side_pilot",
                "features": features,
                "model": "official_scotus_oral_argument_rich_side_features",
                "source": "supremecourt.gov",
                "transcript_count": len(case_rows),
            }
        )
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Build richer deterministic oral argument side/skepticism features.")
    parser.add_argument("--transcripts", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit-cases", type=int)
    args = parser.parse_args()

    rows = build_features(read_jsonl(args.transcripts), limit_cases=args.limit_cases)
    write_jsonl(args.output, rows)
    print(json.dumps({"output": str(args.output), "rows": len(rows)}, indent=2))


if __name__ == "__main__":
    main()
