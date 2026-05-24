from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BARRETT_CASE_ID = "barrett_v_united_states_2026"
TARGET_JUSTICE = "samuel_alito"
EXTRA_ISSUE_TAGS = [
    "cumulative convictions",
    "double counting",
    "blockburger",
    "rule of lenity",
    "firearms offenses",
    "unit of prosecution",
    "lesser included offense",
    "924c",
    "924j",
    "multiplicity",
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
    "Predecision Alito-specific Barrett multiplicity context. first_party is Dwayne Barrett; "
    "second_party is the United States. This is not a lenient-sentence or sympathy question: "
    "Barrett remains convicted of grave robbery and murder-related conduct. The narrow issue "
    "is whether the same Section 924(c) firearm violation can be both the predicate component "
    "of a Section 924(j) murder conviction and a separate standalone conviction for the same "
    "act. A first_party path is duplicate-predicate merger: Section 924(j) expressly depends "
    "on committing a killing in the course of a 924(c) violation, so the incorporated 924(c) "
    "violation is not a second unit of prosecution unless Congress clearly says to stack both "
    "convictions. Vacating the duplicate 924(c) conviction does not under-punish the homicide; "
    "it preserves the 924(j) conviction while avoiding multiplicity. A second_party path is "
    "that each count has different elements, but test whether that formalism misses that one "
    "count uses the same 924(c) violation as an element of the other. Side mapping: first_party "
    "means the same single act cannot support both convictions; second_party means separate "
    "convictions under both provisions are allowed."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_barrett_alito_duplicate_predicate_gate.jsonl")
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
                + " Candidate run tests a narrow Alito duplicate-predicate merger frame."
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
