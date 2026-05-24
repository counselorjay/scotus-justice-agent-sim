from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BARRETT_CASE_ID = "barrett_v_united_states_2026"
TARGET_JUSTICES = {"clarence_thomas", "samuel_alito"}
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


BASE_CONTEXT = (
    "Predecision Barrett Section 924(c)/924(j) multiplicity context. first_party is "
    "Dwayne Barrett; second_party is the United States. Treat this as a statutory "
    "multiplicity and lesser-included-offense question, not as a sentencing sympathy case. "
    "The key statutory relation is that Section 924(j) punishes a killing committed in the "
    "course of a Section 924(c) violation. A first_party path is that when the same firearm "
    "use, same predicate crime, and same death supply both counts, the 924(c) offense is a "
    "predicate or lesser-included component of the 924(j) offense, so separate convictions "
    "for both count the same unit of conduct twice absent a clear congressional command. "
    "Blockburger is not a mechanical license to stack convictions when Congress built one "
    "offense on the other. Lora's treatment of 924(j) as distinct for consecutive-sentencing "
    "purposes does not necessarily authorize cumulative convictions for the same act. A "
    "second_party path is separate elements and violent-crime seriousness, but test whether "
    "that overlooks the incorporated 924(c) violation and creates multiplicity. Side mapping: "
    "first_party means the same single act cannot support both convictions; second_party "
    "means separate convictions under both provisions are allowed."
)


JUSTICE_NOTES = {
    "clarence_thomas": (
        "For Justice Thomas, emphasize statutory text and original double-jeopardy limits "
        "on multiple punishments without clear legislative authorization. The incorporated "
        "924(c) violation is the textual doorway into 924(j), which supports merger for the "
        "same act."
    ),
    "samuel_alito": (
        "For Justice Alito, emphasize that the government may charge serious robbery and "
        "murder conduct, but multiplicity doctrine still polices duplicate convictions when "
        "one federal firearms offense is the predicate component of the other for the same "
        "act."
    ),
}


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_barrett_thomas_alito_924j_merger_gate.jsonl")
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
            row["justice_context"] = {
                justice: f"{BASE_CONTEXT}\n\n{JUSTICE_NOTES[justice]}"
                for justice in TARGET_JUSTICES
            }
            row["prompt_modules"] = ["case_guidance", "case_characterization", "side_mapping"]
            row["prompt_module_exclusions"] = {
                justice: ["case_guidance", "case_characterization", "side_mapping"]
                for justice in sorted(ALL_JUSTICES - TARGET_JUSTICES)
            }
            row["notes"] = (
                row.get("notes", "")
                + " Candidate run tests a Thomas/Alito 924(c)-924(j) merger frame."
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
