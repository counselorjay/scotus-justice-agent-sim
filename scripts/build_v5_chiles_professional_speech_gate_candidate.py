from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


CHILES_CASE_ID = "chiles_v_salazar_2026"
EXTRA_ISSUE_TAGS = [
    "free speech",
    "professional speech",
    "content discrimination",
    "viewpoint discrimination",
    "nifla",
    "conversion therapy",
]
ACTIVE_JUSTICES = {
    "john_roberts",
    "sonia_sotomayor",
    "elena_kagan",
    "brett_kavanaugh",
    "amy_coney_barrett",
}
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
    "Predecision Chiles professional-speech context. first_party is Kaley Chiles; "
    "second_party is Colorado official Patty Salazar. The issue is the Free Speech "
    "Clause question whether Colorado may prohibit counseling conversations aimed at "
    "changing sexual orientation or gender identity for minors. Do not treat the law "
    "as ordinary licensing or malpractice regulation without analyzing whether it "
    "targets what the counselor may say. A first_party path for Chiles is speech-first: "
    "talk therapy is carried out through words, the statute restricts particular "
    "messages and client goals, and the Court has been skeptical of creating a broad "
    "professional-speech category that receives only rational-basis review. NIFLA-style "
    "reasoning, content/viewpoint concerns, religiously informed counseling, and "
    "pre-enforcement chilling effects can support heightened scrutiny even for justices "
    "who accept professional regulation generally. A second_party path for Colorado is "
    "conduct/regulation: the state regulates licensed professional treatment of minors "
    "and may restrict harmful therapeutic practices even when treatment uses speech. "
    "Test whether that conduct framing can survive if the legal rule turns on the "
    "content and purpose of the counselor's words. Side mapping: first_party means the "
    "conversion-therapy restriction violates or burdens protected speech; second_party "
    "means Colorado may enforce the professional-conduct regulation."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_chiles_professional_speech_gate.jsonl")
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        case_id = row["case_id"]
        if case_id == CHILES_CASE_ID:
            for tag in EXTRA_ISSUE_TAGS:
                if tag not in row.get("issue_tags", []):
                    row.setdefault("issue_tags", []).append(tag)
            row["justice_context"] = {justice: CONTEXT for justice in ACTIVE_JUSTICES}
        row["side_labels"] = POSTURE_LABELS.get(case_id, row.get("side_labels", {}))
        if case_id in CASE_CHARACTERIZATIONS:
            characterization = dict(CASE_CHARACTERIZATIONS[case_id])
            characterization["side_mapping"] = row["side_labels"]
            row["case_characterization"] = characterization
        if case_id == CHILES_CASE_ID:
            row["prompt_modules"] = ["case_guidance", "case_characterization", "side_mapping"]
            row["prompt_module_exclusions"] = {
                justice: ["case_guidance", "case_characterization", "side_mapping"]
                for justice in sorted(ALL_JUSTICES - ACTIVE_JUSTICES)
            }
        else:
            row["prompt_modules"] = []
        row["notes"] = (
            row.get("notes", "")
            + " Candidate run tests professional-speech guidance for the currently missed Chiles rows only."
        ).strip()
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
