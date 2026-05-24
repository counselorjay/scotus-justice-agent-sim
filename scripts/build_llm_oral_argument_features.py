#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

from scotus_sim.evaluation import read_jsonl, write_jsonl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_oral_argument_features_v3 import argument_sections


VALID_LABELS = {
    "petitioner_skepticism": {"low", "medium", "high", "unclear"},
    "respondent_skepticism": {"low", "medium", "high", "unclear"},
    "petitioner_concessions": {"none", "minor", "major", "unclear"},
    "respondent_concessions": {"none", "minor", "major", "unclear"},
    "petitioner_limiting_principle_trouble": {"low", "medium", "high", "unclear"},
    "respondent_limiting_principle_trouble": {"low", "medium", "high", "unclear"},
    "apparent_pressure_side": {"petitioner", "respondent", "balanced", "unclear"},
    "apparent_coalition_pressure": {
        "conservative_to_petitioner",
        "conservative_to_respondent",
        "liberal_to_petitioner",
        "liberal_to_respondent",
        "cross_ideological_petitioner",
        "cross_ideological_respondent",
        "mixed",
        "unclear",
    },
}


def compact_text(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    head = text[: limit // 2]
    tail = text[-limit // 2 :]
    return f"{head}\n...[middle omitted for length]...\n{tail}"


def side_balanced_text(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    sections = argument_sections(text)
    by_side: dict[str, list[str]] = {"petitioner": [], "respondent": [], "other": []}
    for section in sections:
        side = section["side"] if section["side"] in by_side else "other"
        by_side[side].append(text[int(section["start"]) : int(section["end"])])
    if not by_side["petitioner"] or not by_side["respondent"]:
        return compact_text(text, limit)
    petitioner_budget = limit // 3
    respondent_budget = limit // 3
    context_budget = limit - petitioner_budget - respondent_budget
    petitioner = compact_text("\n".join(by_side["petitioner"]), petitioner_budget)
    respondent = compact_text("\n".join(by_side["respondent"]), respondent_budget)
    context = compact_text(text, context_budget)
    return (
        "[CASE CONTEXT WINDOW]\n"
        f"{context}\n\n"
        "[PETITIONER-SIDE ARGUMENT WINDOW]\n"
        f"{petitioner}\n\n"
        "[RESPONDENT-SIDE ARGUMENT WINDOW]\n"
        f"{respondent}"
    )


def transcript_excerpt(text: str, limit: int, window_mode: str) -> str:
    if window_mode == "side_balanced":
        return side_balanced_text(text, limit)
    return compact_text(text, limit)


def load_case_ids(path: Path | None) -> set[str] | None:
    if path is None:
        return None
    return {line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}


def select_transcripts(rows: list[dict], case_ids: set[str] | None, max_cases: int) -> list[dict]:
    selected = []
    seen = set()
    for row in rows:
        case_id = row.get("case_id")
        if not case_id or row.get("extract_status") != "ok" or not row.get("text_path"):
            continue
        if case_ids is not None and case_id not in case_ids:
            continue
        if case_id in seen:
            continue
        path = Path(row["text_path"])
        if not path.exists():
            continue
        selected.append(row)
        seen.add(case_id)
        if len(selected) >= max_cases:
            break
    return selected


def prompt_for_transcript(row: dict, transcript_text: str) -> str:
    labels = {key: sorted(values) for key, values in VALID_LABELS.items()}
    return f"""
You are extracting post-argument structured features for a Supreme Court forecasting research prototype.
Use only the official oral argument transcript excerpt below. Do not infer the actual case outcome.
Return JSON only.

Case:
case_id: {row.get('case_id')}
case_name: {row.get('case_name')}
docket_number: {row.get('docket_number')}
argument_date: {row.get('argument_date')}

Allowed labels:
{json.dumps(labels, sort_keys=True)}

Return exactly this JSON object shape:
{{
  "petitioner_skepticism": "...",
  "respondent_skepticism": "...",
  "petitioner_concessions": "...",
  "respondent_concessions": "...",
  "petitioner_limiting_principle_trouble": "...",
  "respondent_limiting_principle_trouble": "...",
  "apparent_pressure_side": "...",
  "apparent_coalition_pressure": "...",
  "confidence": "low|medium|high",
  "evidence": ["short transcript-grounded note", "short transcript-grounded note"]
}}

Transcript excerpt:
{transcript_text}
""".strip()


def ollama_generate(prompt: str, base_url: str, model: str, timeout: int, seed: int | None) -> str:
    options: dict[str, Any] = {"temperature": 0, "num_predict": 512}
    if seed is not None:
        options["seed"] = seed
    payload: dict[str, Any] = {
        "format": "json",
        "model": model,
        "options": options,
        "prompt": prompt,
        "stream": False,
    }
    if model.startswith(("qwen3", "gemma4")):
        payload["think"] = False
    request = urllib.request.Request(
        f"{base_url.rstrip('/')}/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.loads(response.read().decode("utf-8"))
    return str(data.get("response") or data.get("thinking") or "").strip()


def parse_json_response(text: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.S)
        if not match:
            raise
        return json.loads(match.group(0))


def normalize_extraction(data: dict) -> tuple[dict, list[str]]:
    errors = []
    normalized = {}
    for key, allowed in VALID_LABELS.items():
        value = str(data.get(key, "unclear")).strip().lower()
        if value not in allowed:
            errors.append(f"{key}={value}")
            value = "unclear"
        normalized[key] = value
    confidence = str(data.get("confidence", "low")).strip().lower()
    if confidence not in {"low", "medium", "high"}:
        errors.append(f"confidence={confidence}")
        confidence = "low"
    evidence = data.get("evidence", [])
    if not isinstance(evidence, list):
        evidence = []
    normalized["confidence"] = confidence
    normalized["evidence"] = [str(item)[:240] for item in evidence[:3]]
    return normalized, errors


def features_from_extraction(extraction: dict) -> dict:
    return {
        f"llm_oral_{key}": value
        for key, value in extraction.items()
        if key not in {"evidence"}
    }


def append_jsonl(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")


def existing_case_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {row["case_id"] for row in read_jsonl(path) if row.get("case_id")}


def run_extraction(
    transcripts: Path,
    output: Path,
    feature_output: Path,
    *,
    case_id_file: Path | None,
    max_cases: int,
    max_chars: int,
    ollama_url: str,
    model: str,
    timeout: int,
    seed: int | None,
    sleep_seconds: float,
    window_mode: str,
    incremental_write: bool,
    resume: bool,
) -> dict:
    rows = read_jsonl(transcripts)
    selected = select_transcripts(rows, load_case_ids(case_id_file), max_cases)
    done = existing_case_ids(output) if resume else set()
    selected = [row for row in selected if row["case_id"] not in done]
    extraction_rows = []
    feature_rows = []
    if incremental_write and not resume:
        output.write_text("", encoding="utf-8")
        feature_output.write_text("", encoding="utf-8")
    for row in selected:
        text = transcript_excerpt(
            Path(row["text_path"]).read_text(encoding="utf-8", errors="ignore"),
            max_chars,
            window_mode,
        )
        prompt = prompt_for_transcript(row, text)
        raw = ollama_generate(prompt, ollama_url, model, timeout, seed)
        parsed = parse_json_response(raw)
        normalized, errors = normalize_extraction(parsed)
        extraction_row = {
            "argument_date": row.get("argument_date"),
            "case_id": row["case_id"],
            "case_name": row.get("case_name", ""),
            "docket_number": row.get("docket_number", ""),
            "extraction": normalized,
            "model": model,
            "source": "supremecourt.gov",
            "validation_errors": errors,
            "window_mode": window_mode,
        }
        feature_row = {
            "case_id": row["case_id"],
            "case_name": row.get("case_name", ""),
            "docket_number": row.get("docket_number", ""),
            "feature_schema": "llm_oral_argument_features_v1_pilot",
            "features": features_from_extraction(normalized),
            "model": "llm_oral_argument_feature_extractor",
            "source": "supremecourt.gov",
            "window_mode": window_mode,
        }
        extraction_rows.append(extraction_row)
        feature_rows.append(feature_row)
        if incremental_write:
            append_jsonl(output, extraction_row)
            append_jsonl(feature_output, feature_row)
            print(
                json.dumps(
                    {
                        "case_id": row["case_id"],
                        "completed": len(extraction_rows),
                        "errors": len(errors),
                        "remaining": len(selected) - len(extraction_rows),
                    },
                    sort_keys=True,
                ),
                flush=True,
            )
        if sleep_seconds:
            time.sleep(sleep_seconds)
    if not incremental_write:
        write_jsonl(output, extraction_rows)
        write_jsonl(feature_output, feature_rows)
    final_extractions = read_jsonl(output) if incremental_write else extraction_rows
    invalid = sum(1 for row in final_extractions if row["validation_errors"])
    return {
        "extractions": str(output),
        "feature_output": str(feature_output),
        "invalid_rows": invalid,
        "rows": len(final_extractions),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build LLM oral argument feature pilot from official transcripts.")
    parser.add_argument("--transcripts", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--feature-output", type=Path, required=True)
    parser.add_argument("--case-id-file", type=Path)
    parser.add_argument("--max-cases", type=int, default=12)
    parser.add_argument("--max-chars", type=int, default=18000)
    parser.add_argument("--ollama-url", default="http://sophies-macbook-pro:11434")
    parser.add_argument("--model", default="qwen3.6:27b-coding-nvfp4")
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--sleep-seconds", type=float, default=0.0)
    parser.add_argument("--window-mode", choices=["head_tail", "side_balanced"], default="head_tail")
    parser.add_argument("--incremental-write", action="store_true")
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    summary = run_extraction(
        args.transcripts,
        args.output,
        args.feature_output,
        case_id_file=args.case_id_file,
        max_cases=args.max_cases,
        max_chars=args.max_chars,
        ollama_url=args.ollama_url,
        model=args.model,
        timeout=args.timeout,
        seed=args.seed,
        sleep_seconds=args.sleep_seconds,
        window_mode=args.window_mode,
        incremental_write=args.incremental_write,
        resume=args.resume,
    )
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
