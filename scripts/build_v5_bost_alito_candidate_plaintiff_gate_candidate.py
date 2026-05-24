from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BOST_CASE_ID = "bost_v_illinois_state_board_of_elections_2026"
TARGET_JUSTICE = "samuel_alito"
EXTRA_ISSUE_TAGS = [
    "standing",
    "candidate standing",
    "election administration",
    "campaign injury",
    "resource diversion",
    "federal election day",
    "regulated plaintiff",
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
    "Predecision Alito-specific Bost standing context. first_party is Michael Bost; "
    "second_party is the Illinois State Board of Elections. Treat this as a threshold "
    "standing question for a candidate plaintiff directly affected by a ballot-receipt "
    "rule, not as a generalized voter-dilution lawsuit. A first_party path is practical "
    "candidate injury: a federal candidate must monitor late-arriving ballots, preserve "
    "evidence, staff counting and recount activity, and make campaign or litigation "
    "decisions because the challenged rule extends the period in which legally decisive "
    "ballots may arrive. Those are concrete operational costs to the candidate's campaign, "
    "not merely ideological disagreement with state election policy. Standing only lets the "
    "candidate litigate whether the rule conflicts with federal Election Day statutes; it "
    "does not decide the statutory merits. A second_party path is generalized grievance, "
    "but test whether that collapses candidate-specific campaign burdens into ordinary "
    "voter dissatisfaction. Side mapping: first_party means Bost has Article III standing; "
    "second_party means the Board wins on no standing."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_bost_alito_candidate_plaintiff_gate.jsonl")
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
                + " Candidate run tests a narrow Alito candidate-plaintiff injury frame."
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
