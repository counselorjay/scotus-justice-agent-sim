from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BARRETT_CASE_ID = "barrett_v_united_states_2026"
TARGET_JUSTICE = "brett_kavanaugh"
EXTRA_ISSUE_TAGS = [
    "cumulative convictions",
    "double counting",
    "blockburger",
    "rule of lenity",
    "firearms offenses",
    "unit of prosecution",
    "lesser included offense",
    "nested statutes",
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
    "Predecision justice-specific cumulative-conviction context for Justice Kavanaugh. "
    "first_party is Dwayne Barrett; second_party is the United States. Treat this as a "
    "statutory-elements and unit-of-prosecution case, not as a dangerousness or sentencing "
    "severity case. A first_party path is that when the same firearm act and same death are "
    "used to support both a predicate firearm offense and a homicide offense built on that "
    "predicate, the statutes may be nested rather than independent units of conviction. "
    "For Kavanaugh, emphasize ordinary statutory structure: Blockburger separate-elements "
    "reasoning is a starting point, but it should not mechanically authorize two convictions "
    "when one provision incorporates or depends on the same conduct charged under the other. "
    "The government needs a clear congressional authorization before stacking cumulative "
    "convictions for the same act. A second_party path is separate elements and prosecutorial "
    "charging discretion, but test whether that overlooks the predicate/lesser-included "
    "relationship and double-counts one unit of conduct. Side mapping: first_party means the "
    "same single act cannot support both convictions; second_party means separate convictions "
    "under both provisions are allowed."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_barrett_kavanaugh_nested_statute_gate.jsonl")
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
        if case_id == BARRETT_CASE_ID:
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
                + " Candidate run tests a narrow Kavanaugh nested-statute cumulative-conviction frame."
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
