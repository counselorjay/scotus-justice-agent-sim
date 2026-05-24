from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BOST_CASE_ID = "bost_v_illinois_state_board_of_elections_2026"
TARGET_JUSTICE = "brett_kavanaugh"
EXTRA_ISSUE_TAGS = [
    "standing",
    "candidate standing",
    "election administration",
    "campaign injury",
    "resource diversion",
    "federal election day",
]
ALL_JUSTICES = {
    "john_roberts",
    "clarence_thomas",
    "samuel_alito",
    "sonia_sotomayor",
    "elena_kagan",
    "neil_gorsuch",
    "brett_kavanaugh",
    "amy_coney_barrett",
    "ketanji_brown_jackson",
}


CONTEXT = (
    "Predecision justice-specific Bost standing context for Justice Kavanaugh. first_party "
    "is Michael Bost; second_party is the Illinois State Board of Elections. Treat this as "
    "an Article III threshold case, not as the merits question whether Illinois actually "
    "violates federal Election Day statutes. For Kavanaugh, emphasize administrable limits "
    "but also that candidate standing can rest on concrete campaign burdens. A first_party "
    "path is narrow: a federal candidate alleges that a state ballot-receipt rule predictably "
    "extends the campaign's monitoring, staffing, litigation, and counting-period resource "
    "obligations after Election Day. That is more particularized than a generalized voter "
    "grievance and is traceable to the challenged receipt window. The standing inquiry only "
    "asks whether the candidate may litigate the statutory Election Day claim, not whether "
    "he wins it. A second_party path is no-standing vote-dilution skepticism, but test "
    "whether that account ignores candidate-specific resource injury. Side mapping: "
    "first_party means Bost has Article III standing; second_party means the Board wins on "
    "no standing."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_bost_kavanaugh_standing_gate.jsonl")
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        case_id = row["case_id"]
        row["side_labels"] = POSTURE_LABELS.get(case_id, row.get("side_labels", {}))
        if case_id in CASE_CHARACTERIZATIONS:
            characterization = dict(CASE_CHARACTERIZATIONS[case_id])
            characterization["side_mapping"] = row["side_labels"]
            row["case_characterization"] = characterization
        if case_id == BOST_CASE_ID:
            for tag in EXTRA_ISSUE_TAGS:
                if tag not in row.get("issue_tags", []):
                    row.setdefault("issue_tags", []).append(tag)
            row["justice_context"] = {TARGET_JUSTICE: CONTEXT}
            row["prompt_modules"] = ["case_guidance", "case_characterization", "side_mapping"]
            row["prompt_module_exclusions"] = {
                justice: ["case_guidance", "case_characterization", "side_mapping"]
                for justice in sorted(ALL_JUSTICES - {TARGET_JUSTICE})
            }
            row["notes"] = (
                row.get("notes", "")
                + " Candidate run tests a narrow Kavanaugh candidate-standing resource-injury frame."
            ).strip()
        else:
            row["prompt_modules"] = []
        rows.append(row)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows)
        + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(rows)} cases to {output}")


if __name__ == "__main__":
    main()
