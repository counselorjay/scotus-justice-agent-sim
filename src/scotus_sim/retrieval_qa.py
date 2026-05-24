from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

from scotus_sim.evaluation import hydrate_prediction_rows, read_jsonl, score_predictions
from scotus_sim.models import repo_path


DEFAULT_WEAK_CASES = [
    "mallory_v_norfolk_southern_2023",
    "cfpb_v_community_financial_2024",
    "harrington_v_purdue_pharma_2024",
    "murthy_v_missouri_2024",
    "campos_chaves_v_garland_2024",
    "andy_warhol_foundation_v_goldsmith_2023",
]


def source_key(source: dict) -> str:
    return source.get("url") or source.get("title") or "unknown"


def source_domain(source: dict) -> str:
    url = source.get("url") or ""
    if not url:
        return "unknown"
    return urlparse(url).netloc or "unknown"


def summarize_case(rows: list[dict]) -> dict:
    total = len(rows)
    correct = sum(1 for row in rows if row.get("correct"))
    wrong = [row for row in rows if not row.get("correct")]
    all_sources = [source for row in rows for source in row.get("retrieved_sources", [])]
    source_counts = Counter(source_key(source) for source in all_sources)
    title_counts = Counter(source.get("title") or "unknown" for source in all_sources)
    role_counts = Counter(source.get("role") or "unknown" for source in all_sources)
    domain_counts = Counter(source_domain(source) for source in all_sources)
    per_justice = []
    for row in sorted(rows, key=lambda item: item["justice_slug"]):
        sources = row.get("retrieved_sources", [])
        unique_sources = {source_key(source) for source in sources}
        duplicate_slots = len(sources) - len(unique_sources)
        per_justice.append(
            {
                "justice_slug": row["justice_slug"],
                "predicted_vote": row.get("predicted_vote"),
                "actual_vote": row.get("actual_vote"),
                "correct": row.get("correct"),
                "retrieved_count": len(sources),
                "unique_retrieved_count": len(unique_sources),
                "duplicate_slots": duplicate_slots,
                "top_sources": [
                    {
                        "title": source.get("title", ""),
                        "date": source.get("date", ""),
                        "role": source.get("role", ""),
                        "score": source.get("score", 0),
                        "url": source.get("url", ""),
                    }
                    for source in sources[:3]
                ],
            }
        )
    duplicate_slots = sum(max(0, count - 1) for count in source_counts.values())
    return {
        "case_id": rows[0]["case_id"] if rows else "",
        "case_name": rows[0].get("case_name", "") if rows else "",
        "total": total,
        "correct": correct,
        "accuracy": correct / total if total else None,
        "wrong_justices": [
            {
                "justice_slug": row["justice_slug"],
                "predicted_vote": row.get("predicted_vote"),
                "actual_vote": row.get("actual_vote"),
            }
            for row in sorted(wrong, key=lambda item: item["justice_slug"])
        ],
        "retrieval": {
            "source_slots": len(all_sources),
            "unique_sources": len(source_counts),
            "duplicate_slots": duplicate_slots,
            "duplicate_rate": duplicate_slots / len(all_sources) if all_sources else None,
            "top_titles": title_counts.most_common(10),
            "roles": role_counts.most_common(),
            "domains": domain_counts.most_common(),
        },
        "per_justice": per_justice,
    }


def build_retrieval_qa(rows: list[dict], weak_cases: list[str]) -> dict:
    rows_by_case: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        rows_by_case[row["case_id"]].append(row)
    selected_cases = weak_cases or [
        case_id
        for case_id, summary in sorted(
            score_predictions(rows)["by_case"].items(),
            key=lambda item: (item[1]["accuracy"], item[0]),
        )[:6]
    ]
    return {
        "cases": [summarize_case(rows_by_case[case_id]) for case_id in selected_cases if case_id in rows_by_case],
        "selected_cases": selected_cases,
    }


def write_markdown(report: dict, path: Path) -> None:
    lines = [
        "# Retrieval QA v1",
        "",
        "This report audits the current best prediction run for weak cases. It focuses on whether the retrieval layer is giving each justice-agent diverse, relevant source material or repetitive/weak evidence.",
        "",
    ]
    for case in report["cases"]:
        lines.extend(
            [
                f"## {case['case_name']}",
                "",
                f"- Case ID: `{case['case_id']}`",
                f"- Accuracy: {case['correct']}/{case['total']} ({case['accuracy']:.1%})",
                f"- Wrong justices: {', '.join(item['justice_slug'] for item in case['wrong_justices']) or 'none'}",
                f"- Retrieved source slots: {case['retrieval']['source_slots']}",
                f"- Unique retrieved sources: {case['retrieval']['unique_sources']}",
                f"- Duplicate slot rate: {case['retrieval']['duplicate_rate']:.1%}",
                f"- Source roles: {case['retrieval']['roles']}",
                f"- Source domains: {case['retrieval']['domains']}",
                "",
                "Top repeated titles:",
            ]
        )
        for title, count in case["retrieval"]["top_titles"][:5]:
            lines.append(f"- {count}x {title}")
        lines.extend(["", "Justice-level retrieval:", ""])
        lines.append("| Justice | Vote | Actual | Correct | Unique/Slots | Top sources |")
        lines.append("|---|---|---|---:|---:|---|")
        for item in case["per_justice"]:
            top_sources = "; ".join(
                f"{source['title']} ({source.get('date') or 'n.d.'})"
                for source in item["top_sources"][:2]
            )
            lines.append(
                f"| {item['justice_slug']} | {item['predicted_vote']} | {item['actual_vote']} | "
                f"{'yes' if item['correct'] else 'no'} | {item['unique_retrieved_count']}/{item['retrieved_count']} | {top_sources} |"
            )
        lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit retrieval quality for weak SCOTUS benchmark cases.")
    parser.add_argument(
        "--predictions",
        type=Path,
        default=repo_path("output", "backtests", "predictions_cases_v2_profiles_qwen35_m5pro.jsonl"),
    )
    parser.add_argument("--cases", type=Path, default=repo_path("evaluation", "cases_v2.jsonl"))
    parser.add_argument("--case-id", action="append", default=[], help="Case ID to include. May be repeated.")
    parser.add_argument("--output-json", type=Path, default=repo_path("output", "retrieval_qa_v1.json"))
    parser.add_argument("--output-md", type=Path, default=repo_path("docs", "retrieval_qa_v1.md"))
    args = parser.parse_args()

    rows = hydrate_prediction_rows(read_jsonl(args.predictions), args.cases)
    report = build_retrieval_qa(rows, args.case_id or DEFAULT_WEAK_CASES)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    write_markdown(report, args.output_md)
    print(f"Wrote {args.output_json}")
    print(f"Wrote {args.output_md}")


if __name__ == "__main__":
    main()
