#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

from scotus_sim.evaluation import read_jsonl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_llm_oral_argument_features import compact_text, load_case_ids, select_transcripts
from build_oral_argument_features_v3 import argument_sections


SIDE_FIELDS = {
    "petitioner": [
        "petitioner_skepticism",
        "petitioner_concessions",
        "petitioner_limiting_principle_trouble",
    ],
    "respondent": [
        "respondent_skepticism",
        "respondent_concessions",
        "respondent_limiting_principle_trouble",
    ],
}


def overlap_length(start: int, end: int, ranges: list[tuple[int, int]]) -> int:
    total = 0
    for range_start, range_end in ranges:
        total += max(0, min(end, range_end) - max(start, range_start))
    return total


def prompt_ranges(text_length: int, max_chars: int) -> list[tuple[int, int]]:
    if text_length <= max_chars:
        return [(0, text_length)]
    half = max_chars // 2
    return [(0, half), (text_length - half, text_length)]


def side_char_totals(text: str) -> dict[str, int]:
    totals: defaultdict[str, int] = defaultdict(int)
    for section in argument_sections(text):
        totals[section["side"]] += max(0, int(section["end"]) - int(section["start"]))
    return dict(totals)


def side_prompt_coverage(text: str, max_chars: int) -> dict[str, dict[str, float | int]]:
    ranges = prompt_ranges(len(text), max_chars)
    totals = defaultdict(int)
    covered = defaultdict(int)
    for section in argument_sections(text):
        side = section["side"]
        length = max(0, int(section["end"]) - int(section["start"]))
        totals[side] += length
        covered[side] += overlap_length(int(section["start"]), int(section["end"]), ranges)
    output = {}
    for side in sorted(set(totals) | {"petitioner", "respondent"}):
        total = totals[side]
        prompt = covered[side]
        output[side] = {
            "full_chars": total,
            "prompt_chars": prompt,
            "prompt_ratio": round(prompt / total, 4) if total else 0.0,
        }
    return output


def balanced_window_coverage(text: str, max_chars: int) -> dict[str, dict[str, float | int]]:
    totals = side_char_totals(text)
    primary_sides = [side for side in ("petitioner", "respondent") if totals.get(side, 0)]
    if not primary_sides:
        return {side: {"full_chars": totals.get(side, 0), "prompt_chars": 0, "prompt_ratio": 0.0} for side in ("petitioner", "respondent")}
    allocation = max_chars // len(primary_sides)
    output = {}
    for side in ("petitioner", "respondent"):
        total = totals.get(side, 0)
        covered = min(total, allocation) if total else 0
        output[side] = {
            "full_chars": total,
            "prompt_chars": covered,
            "prompt_ratio": round(covered / total, 4) if total else 0.0,
        }
    return output


def unclear_count(extraction: dict, side: str) -> int:
    return sum(1 for field in SIDE_FIELDS[side] if extraction.get(field) == "unclear")


def average(values: list[float]) -> float:
    return round(statistics.mean(values), 4) if values else 0.0


def distribution(rows: list[dict], key: str) -> dict[str, int]:
    return dict(sorted(Counter(str(row.get(key, "")) for row in rows).items()))


def build_audit(
    transcripts: Path,
    extractions: Path,
    case_id_file: Path,
    *,
    max_cases: int,
    max_chars: int,
) -> dict:
    transcript_rows = select_transcripts(read_jsonl(transcripts), load_case_ids(case_id_file), max_cases)
    extraction_by_case = {row["case_id"]: row for row in read_jsonl(extractions)}
    case_rows = []
    for row in transcript_rows:
        case_id = row["case_id"]
        extraction_row = extraction_by_case.get(case_id)
        if not extraction_row:
            continue
        text = Path(row["text_path"]).read_text(encoding="utf-8", errors="ignore")
        current = side_prompt_coverage(text, max_chars)
        balanced = balanced_window_coverage(text, max_chars)
        extraction = extraction_row["extraction"]
        case_rows.append(
            {
                "argument_date": row.get("argument_date", ""),
                "case_id": case_id,
                "case_name": row.get("case_name", ""),
                "confidence": extraction.get("confidence", ""),
                "current_prompt_coverage": current,
                "balanced_window_coverage": balanced,
                "excerpt_char_count": len(compact_text(text, max_chars)),
                "extraction_pressure_side": extraction.get("apparent_pressure_side", ""),
                "petitioner_unclear_fields": unclear_count(extraction, "petitioner"),
                "respondent_unclear_fields": unclear_count(extraction, "respondent"),
                "respondent_coverage_gain_if_balanced": round(
                    balanced["respondent"]["prompt_ratio"] - current["respondent"]["prompt_ratio"], 4
                ),
                "text_char_count": len(text),
            }
        )

    current_petitioner = [
        row["current_prompt_coverage"]["petitioner"]["prompt_ratio"] for row in case_rows
    ]
    current_respondent = [
        row["current_prompt_coverage"]["respondent"]["prompt_ratio"] for row in case_rows
    ]
    balanced_petitioner = [
        row["balanced_window_coverage"]["petitioner"]["prompt_ratio"] for row in case_rows
    ]
    balanced_respondent = [
        row["balanced_window_coverage"]["respondent"]["prompt_ratio"] for row in case_rows
    ]
    respondent_unclear_by_zero_coverage = defaultdict(list)
    for row in case_rows:
        zero = row["current_prompt_coverage"]["respondent"]["prompt_chars"] == 0
        respondent_unclear_by_zero_coverage[str(zero).lower()].append(row["respondent_unclear_fields"])

    summary = {
        "case_count": len(case_rows),
        "confidence_distribution": distribution(case_rows, "confidence"),
        "current_prompt_average_coverage_ratio": {
            "petitioner": average(current_petitioner),
            "respondent": average(current_respondent),
        },
        "balanced_window_average_coverage_ratio": {
            "petitioner": average(balanced_petitioner),
            "respondent": average(balanced_respondent),
        },
        "mean_respondent_coverage_gain_if_balanced": average(
            [row["respondent_coverage_gain_if_balanced"] for row in case_rows]
        ),
        "respondent_zero_prompt_coverage_cases": sum(
            1 for row in case_rows if row["current_prompt_coverage"]["respondent"]["prompt_chars"] == 0
        ),
        "respondent_unclear_fields_avg_by_zero_coverage": {
            key: average(values) for key, values in sorted(respondent_unclear_by_zero_coverage.items())
        },
        "side_unclear_field_averages": {
            "petitioner": average([row["petitioner_unclear_fields"] for row in case_rows]),
            "respondent": average([row["respondent_unclear_fields"] for row in case_rows]),
        },
        "top_respondent_coverage_gain_cases": sorted(
            [
                {
                    "case_id": row["case_id"],
                    "case_name": row["case_name"],
                    "gain": row["respondent_coverage_gain_if_balanced"],
                    "respondent_unclear_fields": row["respondent_unclear_fields"],
                }
                for row in case_rows
            ],
            key=lambda item: (item["gain"], item["respondent_unclear_fields"]),
            reverse=True,
        )[:10],
    }
    return {"case_rows": case_rows, "summary": summary}


def write_markdown(path: Path, audit: dict) -> None:
    summary = audit["summary"]
    lines = [
        "# LLM Oral Extraction Bias Audit V1",
        "",
        "This audit checks whether the scaled LLM oral feature run was biased by transcript excerpt selection before any revised feature map is scored.",
        "",
        "## Summary",
        "",
        f"- Cases audited: {summary['case_count']}",
        f"- Confidence distribution: {summary['confidence_distribution']}",
        f"- Current prompt average coverage: {summary['current_prompt_average_coverage_ratio']}",
        f"- Balanced-window expected coverage: {summary['balanced_window_average_coverage_ratio']}",
        f"- Mean respondent coverage gain if balanced: {summary['mean_respondent_coverage_gain_if_balanced']}",
        f"- Respondent zero-prompt-coverage cases: {summary['respondent_zero_prompt_coverage_cases']}",
        f"- Side unclear-field averages: {summary['side_unclear_field_averages']}",
        f"- Respondent unclear fields by zero coverage: {summary['respondent_unclear_fields_avg_by_zero_coverage']}",
        "",
        "## Largest Respondent Coverage Gains",
        "",
        "| case_id | gain | respondent unclear fields | case |",
        "| --- | ---: | ---: | --- |",
    ]
    for row in summary["top_respondent_coverage_gain_cases"]:
        name = str(row["case_name"]).replace("|", " ")
        lines.append(f"| `{row['case_id']}` | {row['gain']} | {row['respondent_unclear_fields']} | {name} |")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The current head/tail excerpt strategy under-samples the respondent side relative to a side-balanced window. A revised LLM extraction pass should use side-balanced transcript excerpts and should be validated for respondent-field missingness before scoring.",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit LLM oral extraction bias from transcript windowing.")
    parser.add_argument("--transcripts", type=Path, required=True)
    parser.add_argument("--extractions", type=Path, required=True)
    parser.add_argument("--case-id-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--max-cases", type=int, default=80)
    parser.add_argument("--max-chars", type=int, default=18000)
    args = parser.parse_args()

    audit = build_audit(
        args.transcripts,
        args.extractions,
        args.case_id_file,
        max_cases=args.max_cases,
        max_chars=args.max_chars,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    write_markdown(args.markdown_output, audit)
    print(json.dumps({"output": str(args.output), "summary": audit["summary"]}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
