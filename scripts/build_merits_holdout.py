from __future__ import annotations

import html
import json
import re
import urllib.request
from pathlib import Path


JUSTICE_SLUGS = {
    "Roberts": "john_roberts",
    "Thomas": "clarence_thomas",
    "Alito": "samuel_alito",
    "Sotomayor": "sonia_sotomayor",
    "Kagan": "elena_kagan",
    "Gorsuch": "neil_gorsuch",
    "Kavanaugh": "brett_kavanaugh",
    "Barrett": "amy_coney_barrett",
    "Jackson": "ketanji_brown_jackson",
}


def compact(value: object) -> str:
    text = re.sub(r"<[^>]+>", " ", str(value or ""))
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def side_for_winner(winner: str, first_party: str, second_party: str) -> str:
    winner_norm = winner.lower()
    first_norm = first_party.lower()
    second_norm = second_party.lower()
    if winner_norm and (winner_norm in first_norm or first_norm in winner_norm):
        return "first_party"
    if winner_norm and (winner_norm in second_norm or second_norm in winner_norm):
        return "second_party"
    raise ValueError(
        f"Cannot map winning_party={winner!r} to first={first_party!r} or second={second_party!r}"
    )


def packet_text(case: dict, detail: dict) -> str:
    return "\n".join(
        [
            f"# Pre-Decision Case Packet: {case['case_name']}",
            "",
            "This packet is built from Oyez case metadata and excludes the Supreme Court's merits",
            "holding, vote breakdown, and opinion reasoning.",
            "",
            f"- Docket: {case.get('docket_number', '')}",
            f"- Decision date: {case['decision_date']}",
            f"- First party label: {detail.get('first_party', '')}",
            f"- Second party label: {detail.get('second_party', '')}",
            f"- Oyez source: {detail.get('href', '')}",
            f"- Justia source: {detail.get('justia_url', '')}",
            "",
            "## Facts",
            case["facts"],
            "",
            "## Question Presented",
            case["question"],
            "",
            "## Lower Court History",
            case.get("lower_court_history", "Not provided."),
            "",
            "## Relevant Text",
            case.get("legal_text", "Not provided."),
            "",
            "## Precedent Notes",
            case.get("precedents", "Not provided."),
        ]
    )


def main() -> None:
    source_manifest = json.loads(Path("output/holdout_v3_oyez_sources.json").read_text())
    v3_by_name = {
        row["case_name"]: row
        for row in (
            json.loads(line)
            for line in Path("evaluation/cases_v3_holdout.jsonl").read_text().splitlines()
            if line.strip()
        )
    }
    packets_root = Path("evaluation/predecision_packets")
    packets_root.mkdir(parents=True, exist_ok=True)

    rows = []
    for source in source_manifest:
        if source["name"] not in v3_by_name:
            continue
        with urllib.request.urlopen(source["href"], timeout=30) as response:
            detail = json.load(response)
        case = dict(v3_by_name[source["name"]])
        decision = (detail.get("decisions") or [{}])[0]
        winner_side = side_for_winner(
            compact(decision.get("winning_party")),
            compact(detail.get("first_party")),
            compact(detail.get("second_party")),
        )
        loser_side = "second_party" if winner_side == "first_party" else "first_party"
        actual_votes = {}
        for vote in decision.get("votes") or []:
            slug = JUSTICE_SLUGS.get((vote.get("member") or {}).get("last_name"))
            if not slug:
                continue
            actual_votes[slug] = winner_side if vote.get("vote") == "majority" else loser_side
        if sorted(actual_votes) != sorted(JUSTICE_SLUGS.values()):
            raise ValueError(f"Missing justice votes for {case['case_id']}")

        case["vote_choices"] = ["first_party", "second_party"]
        case["side_labels"] = {
            "first_party": compact(detail.get("first_party")),
            "second_party": compact(detail.get("second_party")),
        }
        case["actual_votes"] = actual_votes
        case["actual_outcome"] = winner_side
        case["merits_label_source"] = "Oyez winning_party mapped to first_party/second_party"
        case["notes"] = (
            "Held-out merits-side benchmark generated from Oyez metadata before iteration; "
            "actual votes map each justice's majority/minority alignment onto the winning or "
            "losing merits side."
        )
        packet_path = packets_root / f"{case['case_id']}.md"
        packet_path.write_text(packet_text(case, detail), encoding="utf-8")
        case["precedent_context_path"] = str(packet_path)
        rows.append(case)

    out = Path("evaluation/cases_v4_merits_holdout.jsonl")
    out.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(rows)} cases to {out}")
    print(f"Wrote packets to {packets_root}")


if __name__ == "__main__":
    main()

