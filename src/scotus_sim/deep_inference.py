from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

from scotus_sim.io_utils import compact_whitespace, ensure_dir, read_jsonl, write_jsonl
from scotus_sim.models import repo_path
from scotus_sim.ollama_client import DEFAULT_OLLAMA_URL, OllamaClient
from scotus_sim.profiles import JUSTICE_PROFILES


HIGH_VALUE_ROLES = {
    "testimony",
    "speech",
    "article",
    "lower_court_opinion",
    "concurrence",
    "dissent",
    "majority",
}

CORPUS_CURRENT_DATE = "2026-05-16"

ROLE_SCORE = {
    "testimony": 90,
    "speech": 85,
    "article": 82,
    "lower_court_opinion": 72,
    "concurrence": 68,
    "dissent": 68,
    "majority": 58,
    "other": 25,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Use an LLM to parse high-value justice documents into structured reasoning "
            "patterns and per-justice synthesis profiles."
        )
    )
    parser.add_argument("--justice", action="append", help="Justice slug to process. Repeatable.")
    parser.add_argument("--metadata-dir", type=Path, default=repo_path("data", "metadata"))
    parser.add_argument("--output-root", type=Path, default=repo_path("output", "deep_inference"))
    parser.add_argument("--docs-root", type=Path, default=repo_path("docs", "deep_profiles"))
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL)
    parser.add_argument("--model", default="qwen3.6:35b")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--limit-docs", type=int, default=6)
    parser.add_argument("--excerpt-chars", type=int, default=12000)
    parser.add_argument("--resume", action="store_true", help="Reuse existing document inferences.")
    return parser.parse_args()


def load_text(row: dict[str, Any], excerpt_chars: int) -> str:
    text_path = row.get("text_path")
    if not text_path:
        return ""
    path = repo_path(text_path)
    if not path.exists():
        return ""
    text = compact_whitespace(path.read_text(encoding="utf-8", errors="ignore"))
    return text[:excerpt_chars]


def date_score(value: str) -> int:
    match = re.search(r"\d{4}", value or "")
    if not match:
        return 0
    return int(match.group(0))


def document_score(row: dict[str, Any]) -> tuple[int, int, str]:
    tags = set(row.get("topic_tags", []))
    role = row.get("role", "other")
    score = ROLE_SCORE.get(role, 20)
    if "deep" in tags:
        score += 35
    if row.get("reliability_level") == "official":
        score += 12
    if row.get("reliability_level") == "institutional":
        score += 8
    if role in HIGH_VALUE_ROLES:
        score += 10
    if row.get("download_status") == "downloaded":
        score += 8
    return (score, date_score(row.get("date", "")), row.get("title", ""))


def select_documents(
    metadata: list[dict[str, Any]], limit_docs: int, excerpt_chars: int
) -> list[dict[str, Any]]:
    candidates = []
    seen_text_hashes = set()
    for row in metadata:
        if row.get("duplicate_of"):
            continue
        if row.get("download_status") in {"metadata_only", "skipped_copyright", "skipped_robots"}:
            continue
        text = load_text(row, excerpt_chars)
        if len(text) < 600:
            continue
        text_fingerprint = row.get("text_sha256") or text[:500]
        if text_fingerprint in seen_text_hashes:
            continue
        seen_text_hashes.add(text_fingerprint)
        enriched = dict(row)
        enriched["_excerpt"] = text
        candidates.append(enriched)
    candidates.sort(key=document_score, reverse=True)
    return candidates[:limit_docs]


def metadata_only_sources(metadata: list[dict[str, Any]]) -> list[dict[str, str]]:
    rows = []
    for row in metadata:
        if row.get("download_status") not in {"metadata_only", "skipped_robots"}:
            continue
        rows.append(
            {
                "title": row.get("title", ""),
                "date": row.get("date", ""),
                "role": row.get("role", ""),
                "citation": row.get("citation", ""),
                "url": row.get("url", ""),
                "notes": row.get("notes", ""),
            }
        )
    return rows[:12]


def extract_json_object(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?", "", cleaned).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()
    try:
        value = json.loads(cleaned)
        if isinstance(value, dict):
            return value
    except json.JSONDecodeError:
        pass
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in model response.")
    value = json.loads(cleaned[start : end + 1])
    if not isinstance(value, dict):
        raise ValueError("Model response JSON was not an object.")
    return value


def listify(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    return [str(value).strip()]


def is_on_or_before_corpus_date(value: str) -> bool:
    if not value:
        return False
    normalized = value[:10]
    if re.fullmatch(r"\d{4}", normalized):
        normalized = f"{normalized}-12-31"
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", normalized):
        return False
    return normalized <= CORPUS_CURRENT_DATE


def remove_bad_future_flags(items: list[str], source_date: str = CORPUS_CURRENT_DATE) -> list[str]:
    if not is_on_or_before_corpus_date(source_date):
        return items
    bad_patterns = (
        "future-dated",
        "future date",
        "future relative",
        "future-dated relative",
        "hypothetical future",
        "fictional/future",
        "fictional context",
        "simulated or projected scenario",
        "simulated/projected",
        "projected scenario",
        "speculative nature",
    )
    filtered = []
    for item in items:
        lowered = item.lower()
        if any(pattern in lowered for pattern in bad_patterns):
            continue
        filtered.append(item)
    return filtered


def normalize_document_inference(
    row: dict[str, Any], parsed: dict[str, Any], model: str
) -> dict[str, Any]:
    result = {
        "document_id": row.get("document_id", ""),
        "justice": row.get("justice", ""),
        "justice_slug": row.get("justice_slug", ""),
        "title": row.get("title", ""),
        "date": row.get("date", ""),
        "role": row.get("role", ""),
        "court_or_publication": row.get("court_or_publication", ""),
        "citation": row.get("citation", ""),
        "url": row.get("url", ""),
        "reliability_level": row.get("reliability_level", ""),
        "model": model,
        "generated": date.today().isoformat(),
        "summary": str(parsed.get("summary", "")).strip(),
        "legal_themes": listify(parsed.get("legal_themes")),
        "interpretive_methods": listify(parsed.get("interpretive_methods")),
        "reasoning_patterns": listify(parsed.get("reasoning_patterns")),
        "issue_areas": listify(parsed.get("issue_areas")),
        "predictive_signals": listify(parsed.get("predictive_signals")),
        "source_anchors": listify(parsed.get("source_anchors")),
        "limits": remove_bad_future_flags(listify(parsed.get("limits")), row.get("date", "")),
    }
    return result


def document_prompt(row: dict[str, Any]) -> str:
    return f"""
You are building an educational SCOTUS justice-agent dataset. Analyze the source below for
retrievable reasoning patterns. This is not a claim to predict real votes.
Current date for corpus interpretation: {CORPUS_CURRENT_DATE}. Do not describe
{CORPUS_CURRENT_DATE} or earlier materials as hypothetical or synthetic merely because they
are recent. If metadata appears internally inconsistent, identify the inconsistency without
assuming fabrication.

Return strict JSON only with these keys:
summary: concise paraphrase of what this source shows.
legal_themes: array of legal themes.
interpretive_methods: array of methods used or endorsed.
reasoning_patterns: array of recurring decision-relevant patterns.
issue_areas: array of issue areas.
predictive_signals: array of cautious signals useful for later simulated votes.
source_anchors: array of short source anchors. Prefer paraphrase; any direct quote must be under 20 words.
limits: array of uncertainties or reasons not to overread the document.

JSON rules: use double quotes, escape internal quotation marks, and do not include markdown.

Metadata:
Justice: {row.get("justice", "")}
Title: {row.get("title", "")}
Date: {row.get("date", "")}
Role: {row.get("role", "")}
Source: {row.get("court_or_publication", "")}
Citation: {row.get("citation", "")}
URL: {row.get("url", "")}

Source excerpt:
{row.get("_excerpt", "")}
""".strip()


def infer_document(
    client: OllamaClient,
    row: dict[str, Any],
    model: str,
    temperature: float,
    seed: int,
) -> dict[str, Any]:
    response = client.generate(
        document_prompt(row),
        model=model,
        temperature=temperature,
        seed=seed,
    )
    try:
        parsed = extract_json_object(response)
        return normalize_document_inference(row, parsed, model)
    except (json.JSONDecodeError, ValueError) as exc:
        fallback = normalize_document_inference(row, {}, model)
        fallback["parse_error"] = str(exc)
        fallback["raw_response_preview"] = response[:1200]
        return fallback


def synthesize_prompt(
    justice: str,
    justice_slug: str,
    inferences: list[dict[str, Any]],
    bibliography_only: list[dict[str, str]],
) -> str:
    return f"""
You are synthesizing an educational SCOTUS justice-agent profile from structured source notes.
Use only the supplied notes and bibliography. Do not invent certainty. Label uncertainty.
Current date for corpus interpretation: {CORPUS_CURRENT_DATE}. Do not describe
{CORPUS_CURRENT_DATE} or earlier materials as hypothetical or synthetic merely because they
are recent. Some document-level notes may incorrectly flag recent dates as future; ignore
those incorrect flags. If metadata appears internally inconsistent, identify the inconsistency
without assuming fabrication.

Return strict JSON only with these keys:
justice: string.
justice_slug: string.
judicial_philosophy_summary: concise source-grounded paragraph.
interpretive_methods: array.
key_issue_areas: array.
reasoning_patterns: array.
representative_sources: array of objects with title, role, date, and why_it_matters.
predictive_cautions: array.
dataset_gaps: array.
recommended_next_sources: array.

JSON rules: use double quotes, escape internal quotation marks, and do not include markdown.

Justice: {justice}
Justice slug: {justice_slug}

Document inferences:
{json.dumps(inferences, ensure_ascii=False, indent=2)}

Bibliography-only or not-yet-stored sources:
{json.dumps(bibliography_only, ensure_ascii=False, indent=2)}
""".strip()


def normalize_profile(
    justice: str, justice_slug: str, parsed: dict[str, Any], model: str
) -> dict[str, Any]:
    return {
        "justice": justice,
        "justice_slug": justice_slug,
        "model": model,
        "generated": date.today().isoformat(),
        "judicial_philosophy_summary": str(parsed.get("judicial_philosophy_summary", "")).strip(),
        "interpretive_methods": listify(parsed.get("interpretive_methods")),
        "key_issue_areas": listify(parsed.get("key_issue_areas")),
        "reasoning_patterns": listify(parsed.get("reasoning_patterns")),
        "representative_sources": parsed.get("representative_sources", []),
        "predictive_cautions": remove_bad_future_flags(listify(parsed.get("predictive_cautions"))),
        "dataset_gaps": remove_bad_future_flags(listify(parsed.get("dataset_gaps"))),
        "recommended_next_sources": listify(parsed.get("recommended_next_sources")),
    }


def sanitize_existing_inference(row: dict[str, Any]) -> dict[str, Any]:
    sanitized = dict(row)
    sanitized["limits"] = remove_bad_future_flags(
        listify(sanitized.get("limits")), sanitized.get("date", "")
    )
    return sanitized


def synthesize_profile(
    client: OllamaClient,
    justice: str,
    justice_slug: str,
    inferences: list[dict[str, Any]],
    bibliography_only: list[dict[str, str]],
    model: str,
    temperature: float,
    seed: int,
) -> dict[str, Any]:
    response = client.generate(
        synthesize_prompt(justice, justice_slug, inferences, bibliography_only),
        model=model,
        temperature=temperature,
        seed=seed,
    )
    try:
        parsed = extract_json_object(response)
        return normalize_profile(justice, justice_slug, parsed, model)
    except (json.JSONDecodeError, ValueError) as exc:
        profile = fallback_profile_from_inferences(justice, justice_slug, inferences, model)
        profile["generation_warning"] = f"LLM synthesis JSON was malformed: {exc}"
        profile["raw_response_preview"] = response[:1200]
        return profile


def unique_limited(items: list[str], limit: int) -> list[str]:
    seen = set()
    result = []
    for item in items:
        normalized = item.strip()
        key = normalized.lower()
        if not normalized or key in seen:
            continue
        seen.add(key)
        result.append(normalized)
        if len(result) >= limit:
            break
    return result


def fallback_profile_from_inferences(
    justice: str, justice_slug: str, inferences: list[dict[str, Any]], model: str
) -> dict[str, Any]:
    methods: list[str] = []
    issue_areas: list[str] = []
    patterns: list[str] = []
    cautions: list[str] = []
    representative_sources = []
    summaries = []
    for row in inferences:
        methods.extend(listify(row.get("interpretive_methods")))
        issue_areas.extend(listify(row.get("issue_areas")))
        patterns.extend(listify(row.get("reasoning_patterns")))
        cautions.extend(listify(row.get("limits")))
        if row.get("summary"):
            summaries.append(str(row["summary"]))
        representative_sources.append(
            {
                "title": row.get("title", ""),
                "role": row.get("role", ""),
                "date": row.get("date", ""),
                "why_it_matters": str(row.get("summary", ""))[:280],
            }
        )
    summary = " ".join(summaries[:2]).strip()
    if not summary:
        summary = (
            "Fallback profile generated from document-level inferences because the "
            "profile synthesis response could not be parsed."
        )
    return {
        "justice": justice,
        "justice_slug": justice_slug,
        "model": model,
        "generated": date.today().isoformat(),
        "judicial_philosophy_summary": summary,
        "interpretive_methods": unique_limited(methods, 10),
        "key_issue_areas": unique_limited(issue_areas, 12),
        "reasoning_patterns": unique_limited(patterns, 14),
        "representative_sources": representative_sources[:8],
        "predictive_cautions": unique_limited(remove_bad_future_flags(cautions), 10),
        "dataset_gaps": [
            "Profile-level synthesis fell back to deterministic aggregation; review source notes before use.",
            "Metadata role labels may require verification against official opinions.",
        ],
        "recommended_next_sources": [
            "Resolve any metadata role inconsistencies against official Supreme Court opinion PDFs.",
            "Add more lower-court, article, speech, and hearing sources where available.",
        ],
    }


def write_profile_markdown(path: Path, profile: dict[str, Any], counts: dict[str, Any]) -> None:
    lines = [
        f"# {profile['justice']} Deep Inference Profile",
        "",
        "Educational simulation profile. This is source-grounded synthesis for retrieval and",
        "benchmarking, not a claim to predict actual votes.",
        "",
        f"- Generated: {profile.get('generated', '')}",
        f"- Model: {profile.get('model', '')}",
        f"- Parsed documents: {counts.get('parsed_documents', 0)}",
        f"- Metadata-only sources considered: {counts.get('bibliography_only_sources', 0)}",
        "",
        "## Summary",
        "",
        profile.get("judicial_philosophy_summary", "") or "No summary generated.",
        "",
        "## Interpretive Methods",
        "",
    ]
    lines.extend(f"- {item}" for item in profile.get("interpretive_methods", []))
    lines.extend(["", "## Reasoning Patterns", ""])
    lines.extend(f"- {item}" for item in profile.get("reasoning_patterns", []))
    lines.extend(["", "## Key Issue Areas", ""])
    lines.extend(f"- {item}" for item in profile.get("key_issue_areas", []))
    lines.extend(["", "## Representative Sources", ""])
    for source in profile.get("representative_sources", []):
        if isinstance(source, dict):
            title = source.get("title", "Untitled")
            role = source.get("role", "")
            why = source.get("why_it_matters", "")
            lines.append(f"- {title} ({role}): {why}")
    lines.extend(["", "## Predictive Cautions", ""])
    lines.extend(f"- {item}" for item in profile.get("predictive_cautions", []))
    lines.extend(["", "## Dataset Gaps", ""])
    lines.extend(f"- {item}" for item in profile.get("dataset_gaps", []))
    lines.extend(["", "## Recommended Next Sources", ""])
    lines.extend(f"- {item}" for item in profile.get("recommended_next_sources", []))
    ensure_dir(path.parent)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def process_justice(
    profile_slug: str,
    metadata_dir: Path,
    output_root: Path,
    docs_root: Path,
    client: OllamaClient,
    model: str,
    temperature: float,
    seed: int,
    limit_docs: int,
    excerpt_chars: int,
    resume: bool,
) -> dict[str, Any]:
    metadata = read_jsonl(metadata_dir / f"{profile_slug}.jsonl")
    if not metadata:
        raise FileNotFoundError(f"No metadata for {profile_slug}")
    justice = metadata[0].get("justice", profile_slug)
    selected = select_documents(metadata, limit_docs, excerpt_chars)
    output_path = output_root / f"{profile_slug}_documents.jsonl"
    existing = {row["document_id"]: row for row in read_jsonl(output_path)} if resume else {}
    inferences = []
    for row in selected:
        document_id = row.get("document_id", "")
        if document_id in existing and not existing[document_id].get("parse_error"):
            inferences.append(sanitize_existing_inference(existing[document_id]))
            continue
        print(f"Inferencing {profile_slug}: {row.get('title', '')[:90]}")
        inferences.append(infer_document(client, row, model, temperature, seed))
    write_jsonl(output_path, inferences)

    bibliography_only = metadata_only_sources(metadata)
    synthesized = synthesize_profile(
        client, justice, profile_slug, inferences, bibliography_only, model, temperature, seed
    )
    counts = {
        "selected_documents": len(selected),
        "parsed_documents": len(inferences),
        "bibliography_only_sources": len(bibliography_only),
        "role_counts": dict(Counter(row.get("role", "other") for row in selected)),
    }
    synthesized["counts"] = counts
    ensure_dir(output_root)
    (output_root / f"{profile_slug}_profile.json").write_text(
        json.dumps(synthesized, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    write_profile_markdown(docs_root / f"{profile_slug}.md", synthesized, counts)
    return {
        "justice": justice,
        "justice_slug": profile_slug,
        **counts,
        "document_output": str(output_path),
        "profile_output": str(output_root / f"{profile_slug}_profile.json"),
        "markdown_output": str(docs_root / f"{profile_slug}.md"),
    }


def main() -> None:
    args = parse_args()
    requested = set(args.justice or [])
    profiles = [profile for profile in JUSTICE_PROFILES if not requested or profile.slug in requested]
    if requested and len(profiles) != len(requested):
        known = {profile.slug for profile in JUSTICE_PROFILES}
        unknown = sorted(requested - known)
        raise ValueError(f"Unknown justice slug(s): {', '.join(unknown)}")

    client = OllamaClient(base_url=args.ollama_url)
    ensure_dir(args.output_root)
    ensure_dir(args.docs_root)
    results = []
    for profile in profiles:
        results.append(
            process_justice(
                profile.slug,
                args.metadata_dir,
                args.output_root,
                args.docs_root,
                client,
                args.model,
                args.temperature,
                args.seed,
                args.limit_docs,
                args.excerpt_chars,
                args.resume,
            )
        )
    manifest = {
        "generated": date.today().isoformat(),
        "model": args.model,
        "ollama_url": args.ollama_url,
        "limit_docs": args.limit_docs,
        "excerpt_chars": args.excerpt_chars,
        "justices": results,
    }
    manifest_path = args.output_root / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {manifest_path}")


if __name__ == "__main__":
    main()
