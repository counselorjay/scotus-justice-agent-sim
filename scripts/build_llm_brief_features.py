#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import time
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any


VALID_LABELS = {
    "lower_court_winner": {"first_party", "second_party", "mixed", "unclear"},
    "supreme_court_requested_action": {"affirm", "reverse", "vacate", "dismiss", "mixed", "unclear"},
    "primary_legal_domain": {
        "administrative",
        "bankruptcy",
        "civil_rights",
        "constitutional",
        "criminal",
        "election",
        "employment",
        "environmental",
        "federal_courts",
        "first_amendment",
        "immigration",
        "intellectual_property",
        "tax",
        "tribal",
        "unclear",
    },
    "decision_axis": {
        "constitutional",
        "statutory",
        "procedural",
        "jurisdictional",
        "remedial",
        "mixed",
        "unclear",
    },
    "petitioner_argument_theme": {
        "textual_plain_meaning",
        "precedent_conflict",
        "history_tradition",
        "practical_consequences",
        "federalism",
        "separation_of_powers",
        "individual_rights",
        "agency_deference",
        "procedural_regularization",
        "unclear",
    },
    "respondent_argument_theme": {
        "textual_plain_meaning",
        "precedent_stability",
        "history_tradition",
        "practical_consequences",
        "federalism",
        "separation_of_powers",
        "government_authority",
        "agency_deference",
        "procedural_barrier",
        "unclear",
    },
    "amicus_support_direction": {"petitioner", "respondent", "both", "unclear"},
    "sg_participation": {"petitioner_side", "respondent_side", "amicus_petitioner", "amicus_respondent", "none", "unclear"},
}

ROLE_PRIORITY = {
    "cert_petition": 1,
    "merits_brief_petitioner": 2,
    "merits_brief_respondent": 3,
    "reply_brief": 4,
    "amicus_brief": 5,
}


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def append_jsonl(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")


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


def read_cases(paths: list[Path]) -> dict[str, dict]:
    cases = {}
    for path in paths:
        for row in read_jsonl(path):
            cases[row["case_id"]] = row
    return cases


def before_decision(row: dict, cases: dict[str, dict]) -> bool:
    case = cases.get(row.get("case_id"), {})
    decision_date = parse_date(case.get("decision_date"))
    if decision_date is None:
        return True
    event_date = parse_date(row.get("event_date"))
    if event_date is None:
        return False
    return event_date < decision_date


def compact_text(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    head = text[: limit // 2]
    tail = text[-limit // 2 :]
    return f"{head}\n...[middle omitted for length]...\n{tail}"


def select_case_documents(
    manifest_rows: list[dict],
    cases: dict[str, dict],
    repo_root: Path,
    max_chars_per_role: int,
) -> dict[str, list[dict]]:
    by_case: dict[str, list[dict]] = defaultdict(list)
    for row in manifest_rows:
        if row.get("extract_status") != "ok" or row.get("role") not in ROLE_PRIORITY:
            continue
        if not before_decision(row, cases):
            continue
        path = repo_root / row.get("text_path", "")
        if not path.exists():
            continue
        enriched = dict(row)
        enriched["_text"] = path.read_text(encoding="utf-8", errors="ignore")
        by_case[row["case_id"]].append(enriched)

    selected = {}
    for case_id, rows in by_case.items():
        rows.sort(key=lambda row: (ROLE_PRIORITY.get(row.get("role"), 99), row.get("event_date", ""), row.get("document_url", "")))
        per_role_chars: dict[str, int] = defaultdict(int)
        kept = []
        for row in rows:
            role = row.get("role", "")
            if per_role_chars[role] >= max_chars_per_role:
                continue
            remaining = max_chars_per_role - per_role_chars[role]
            text = compact_text(row.pop("_text"), min(remaining, max_chars_per_role))
            if not text:
                continue
            per_role_chars[role] += len(text)
            row["text_excerpt"] = text
            kept.append(row)
        selected[case_id] = kept
    return selected


def prompt_for_case(case: dict, docs: list[dict]) -> str:
    doc_sections = []
    for row in docs:
        doc_sections.append(
            "\n".join(
                [
                    f"ROLE: {row.get('role', '')}",
                    f"EVENT: {row.get('event_text', '')}",
                    f"URL: {row.get('document_url', '')}",
                    f"TEXT: {row.get('text_excerpt', '')}",
                ]
            )
        )
    labels = {key: sorted(values) for key, values in VALID_LABELS.items()}
    return f"""
You are extracting pre-decision structured features for a Supreme Court forecasting research prototype.
Use only the case packet below. Do not infer actual Supreme Court outcome. Return JSON only.

Case:
case_id: {case.get('case_id')}
case_name: {case.get('case_name')}
facts: {case.get('facts', '')}
question: {case.get('question', '')}
lower_court_history: {case.get('lower_court_history', '')}

Allowed labels:
{json.dumps(labels, sort_keys=True)}

Return exactly this JSON object shape:
{{
  "lower_court_winner": "...",
  "supreme_court_requested_action": "...",
  "primary_legal_domain": "...",
  "decision_axis": "...",
  "petitioner_argument_theme": "...",
  "respondent_argument_theme": "...",
  "amicus_support_direction": "...",
  "sg_participation": "...",
  "confidence": "low|medium|high",
  "evidence": ["short source-grounded note", "short source-grounded note"]
}}

Case packet:
{chr(10).join(doc_sections)}
""".strip()


def ollama_generate(prompt: str, base_url: str, model: str, timeout: int, seed: int | None) -> str:
    options: dict[str, Any] = {"temperature": 0, "num_predict": 512}
    if seed is not None:
        options["seed"] = seed
    payload: dict[str, Any] = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": options,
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


def normalize_extraction(raw: dict) -> dict:
    normalized = {}
    for key, allowed in VALID_LABELS.items():
        value = str(raw.get(key, "unclear")).strip().lower().replace(" ", "_")
        normalized[key] = value if value in allowed else "unclear"
    confidence = str(raw.get("confidence", "low")).strip().lower()
    normalized["confidence"] = confidence if confidence in {"low", "medium", "high"} else "low"
    evidence = raw.get("evidence", [])
    if not isinstance(evidence, list):
        evidence = [str(evidence)]
    normalized["evidence"] = [str(item).strip()[:240] for item in evidence if str(item).strip()][:3]
    return normalized


def feature_row(case: dict, extraction: dict, model: str, source_rows: int) -> dict:
    features = {f"llm_{key}": value for key, value in extraction.items() if key != "evidence"}
    return {
        "case_id": case["case_id"],
        "case_name": case.get("case_name", ""),
        "feature_schema": "llm_brief_features_v1",
        "features": features,
        "model": model,
        "notes": {"evidence": extraction.get("evidence", [])},
        "source_rows": source_rows,
    }


def existing_case_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {row["case_id"] for row in read_jsonl(path)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract compact LLM features from official pre-decision SCOTUS brief text.")
    parser.add_argument("--text-manifest", type=Path, required=True)
    parser.add_argument("--cases", type=Path, action="append", required=True)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--raw-output", type=Path, required=True)
    parser.add_argument("--ollama-url", default="http://georges-macbook-pro:11434")
    parser.add_argument("--model", default="gpt-oss:120b")
    parser.add_argument("--timeout", type=int, default=900)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--max-chars-per-role", type=int, default=12000)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    cases = read_cases(args.cases)
    manifest_rows = read_jsonl(args.text_manifest)
    docs_by_case = select_case_documents(manifest_rows, cases, args.repo_root, args.max_chars_per_role)
    done = existing_case_ids(args.output) if args.resume else set()
    case_ids = [case_id for case_id in sorted(cases) if case_id in docs_by_case and case_id not in done]
    if args.limit:
        case_ids = case_ids[: args.limit]

    for index, case_id in enumerate(case_ids, start=1):
        case = cases[case_id]
        docs = docs_by_case[case_id]
        prompt = prompt_for_case(case, docs)
        started = time.time()
        try:
            response = ollama_generate(prompt, args.ollama_url, args.model, args.timeout, args.seed)
            parsed = parse_json_response(response)
            extraction = normalize_extraction(parsed)
            status = "ok"
            error = ""
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError) as exc:
            response = ""
            extraction = normalize_extraction({})
            status = "error"
            error = str(exc)
        elapsed = time.time() - started
        append_jsonl(
            args.raw_output,
            {
                "case_id": case_id,
                "case_name": case.get("case_name", ""),
                "elapsed_seconds": elapsed,
                "error": error,
                "model": args.model,
                "response": response,
                "status": status,
                "source_rows": len(docs),
            },
        )
        append_jsonl(args.output, feature_row(case, extraction, args.model, len(docs)))
        print(json.dumps({"case_id": case_id, "index": index, "status": status, "elapsed_seconds": round(elapsed, 2)}), flush=True)


if __name__ == "__main__":
    main()
