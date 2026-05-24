from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BOST_CASE_ID = "bost_v_illinois_state_board_of_elections_2026"
TARGET_JUSTICE = "john_roberts"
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
    "Predecision justice-specific Bost standing context for Chief Justice Roberts. "
    "first_party is Michael Bost; second_party is the Illinois State Board of Elections. "
    "Frame the case as a modest Article III access question for a federal candidate, not "
    "as a merits decision about whether Illinois unlawfully extends Election Day. For "
    "Roberts, emphasize administrability and a narrow limiting principle: candidates are "
    "not ordinary voters asserting abstract vote dilution when they allege predictable, "
    "campaign-specific monitoring and resource costs caused by an extended ballot-receipt "
    "period. A first_party path is that those concrete post-election campaign burdens are "
    "particularized, traceable to the challenged rule, and redressable by a favorable "
    "standing ruling. The Court can recognize standing while leaving the statutory merits "
    "for later proceedings. A second_party path is generalized grievance/no merits injury, "
    "but test whether that collapses candidate-resource injury into voter standing. Side "
    "mapping: first_party means Bost has Article III standing; second_party means the "
    "Board wins on no standing."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_bost_roberts_standing_gate.jsonl")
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
                + " Candidate run tests a narrow Roberts candidate-standing access frame."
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
