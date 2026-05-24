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
    "duplicate conviction",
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
    "Predecision Alito-specific Barrett duplicate-conviction context. first_party is "
    "Dwayne Barrett; second_party is the United States. Keep the frame narrow: the issue is "
    "not whether Barrett's conduct was grave or whether the 924(j) homicide conviction can "
    "stand. The issue is whether a second, standalone 924(c) conviction may also stand when "
    "that exact 924(c) violation is the predicate element used to prove the 924(j) count. "
    "A first_party path follows duplicate-conviction principles: even if concurrent or "
    "related sentences could be imposed, an unauthorized extra conviction has collateral "
    "consequences and should be vacated when Congress did not clearly authorize cumulative "
    "convictions. Section 924(j) incorporates the 924(c) violation, so for the same firearm "
    "act and same predicate offense the 924(c) count functions as a lesser-included or "
    "predicate component. Blockburger's different-elements shorthand should not obscure the "
    "incorporation structure or create two convictions from one unit of conduct. A "
    "second_party path is separate statutory elements, but test whether that misses the "
    "Ball-style duplicate-conviction concern and the lack of clear stacking authorization. "
    "Side mapping: first_party means the same single act cannot support both convictions; "
    "second_party means separate convictions under both provisions are allowed."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_barrett_alito_ball_duplicate_conviction_gate.jsonl")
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
                + " Candidate run tests an Alito Ball-style duplicate-conviction frame."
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
