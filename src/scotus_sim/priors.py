from __future__ import annotations

import json
from pathlib import Path


def read_prior_cases(path: Path | None) -> list[dict]:
    if path is None or not path.exists():
        return []
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def justice_prior_context(
    justice_slug: str,
    issue_tags: list[str] | None,
    prior_cases: list[dict],
    limit: int = 6,
) -> str:
    """Summarize predeclared training-case examples that overlap the current issue tags."""
    tags = {tag.lower() for tag in issue_tags or []}
    examples = []
    for case in prior_cases:
        case_tags = {tag.lower() for tag in case.get("issue_tags", [])}
        overlap = sorted(tags & case_tags)
        actual_vote = (case.get("actual_votes") or {}).get(justice_slug)
        if not overlap or not actual_vote:
            continue
        examples.append(
            {
                "overlap": overlap,
                "case_name": case.get("case_name", case.get("case_id", "")),
                "decision_date": case.get("decision_date", ""),
                "vote": actual_vote,
                "side_label": (case.get("side_labels") or {}).get(actual_vote, ""),
            }
        )
    examples.sort(key=lambda item: (-len(item["overlap"]), item["decision_date"], item["case_name"]))
    if not examples:
        return (
            "No overlapping predeclared training examples were found for this justice and issue "
            "tag set. Do not infer a prior from missing data."
        )

    lines = [
        "Structured justice prior from predeclared training cases:",
        "Use these only as historical tendencies, not as answer keys for the current held-out case.",
    ]
    for item in examples[:limit]:
        side = f" ({item['side_label']})" if item["side_label"] else ""
        lines.append(
            f"- {item['case_name']} [{item['decision_date']}], overlap={', '.join(item['overlap'])}: "
            f"voted `{item['vote']}`{side}"
        )
    return "\n".join(lines)

