from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


ELLINGBURG_CASE_ID = "ellingburg_v_united_states_2026"
TARGET_JUSTICE = "amy_coney_barrett"
EXTRA_ISSUE_TAGS = [
    "restitution",
    "ex post facto",
    "criminal judgment",
    "sentencing",
    "retroactivity",
    "punishment",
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
    "Predecision justice-specific Ex Post Facto context for Justice Barrett. first_party is "
    "Holsey Ellingburg; second_party is the United States. Treat the question as whether a "
    "later statute can extend and harden the legal consequences of a completed criminal "
    "offense. The fact that restitution compensates victims does not end the analysis when "
    "the obligation was imposed in a criminal judgment, triggered by conviction, collected "
    "as part of sentencing, and retroactively extended after the original payment period. "
    "For Justice Barrett, emphasize textual statutory timing, criminal-judgment structure, "
    "and the Ex Post Facto rule against increasing punishment after the crime. A first_party "
    "path is that retroactively applying the MVRA's longer enforcement period and mandatory "
    "interest increases the penal consequences attached to the 1995 bank robbery. A "
    "second_party path is that restitution is primarily remedial debt collection, but do "
    "not let the civil-compensation label override the criminal sentencing context. Side "
    "mapping: first_party means MVRA restitution is penal for Ex Post Facto purposes here; "
    "second_party means the later enforcement regime can apply."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_ellingburg_acb_ex_post_facto_gate.jsonl")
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
        if case_id == ELLINGBURG_CASE_ID:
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
                + " Candidate run tests a narrow Justice Barrett Ex Post Facto restitution frame."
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
