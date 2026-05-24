from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BOST_CASE_ID = "bost_v_illinois_state_board_of_elections_2026"
TARGET_JUSTICES = {"clarence_thomas", "samuel_alito", "amy_coney_barrett"}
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


BASE_CONTEXT = (
    "Predecision Bost candidate-standing context. first_party is Michael Bost; "
    "second_party is the Illinois State Board of Elections. Treat this as an Article III "
    "standing threshold question, not as a final merits ruling on the federal Election Day "
    "statutes. A first_party path is narrow: federal candidates are not ordinary voters "
    "asserting only abstract vote dilution when they allege predictable campaign-specific "
    "monitoring, staffing, litigation, and ballot-counting resource costs from an extended "
    "post-Election-Day receipt window. Those concrete campaign burdens can be particularized, "
    "traceable to the challenged rule, and redressable by allowing the statutory challenge "
    "to proceed. A second_party path is generalized-grievance skepticism, but test whether "
    "that ignores candidate-specific resource injury. Side mapping: first_party means Bost "
    "has Article III standing; second_party means the Board wins on no standing."
)


JUSTICE_NOTES = {
    "clarence_thomas": (
        "For Justice Thomas, emphasize text, historical limits on federal judicial power, "
        "and the difference between generalized voter injury and a candidate's concrete "
        "campaign-resource injury. Recognizing standing here need not expand voter standing "
        "because the candidate alleges operational costs imposed by the challenged rule."
    ),
    "samuel_alito": (
        "For Justice Alito, emphasize practical election-administration injury to a federal "
        "candidate and skepticism that state officials can avoid review by calling forced "
        "post-election monitoring a generalized grievance. Standing only opens the courthouse "
        "door; it does not decide the merits."
    ),
    "amy_coney_barrett": (
        "For Justice Barrett, emphasize the clean threshold/merits distinction and ordinary "
        "Article III causation. The candidate's asserted resource diversion from the post-"
        "Election-Day receipt period is a concrete injury even if the statutory merits remain "
        "for later proceedings."
    ),
}


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_bost_conservative_standing_gate.jsonl")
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
            row["justice_context"] = {
                justice: f"{BASE_CONTEXT}\n\n{note}"
                for justice, note in JUSTICE_NOTES.items()
            }
            row["prompt_modules"] = ["case_guidance", "case_characterization", "side_mapping"]
            row["prompt_module_exclusions"] = {
                justice: ["case_guidance", "case_characterization", "side_mapping"]
                for justice in sorted(ALL_JUSTICES - TARGET_JUSTICES)
            }
            row["notes"] = (
                row.get("notes", "")
                + " Candidate run tests narrow Thomas/Alito/Barrett candidate-standing resource-injury frames."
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
