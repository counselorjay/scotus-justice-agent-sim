from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


CHILES_CASE_ID = "chiles_v_salazar_2026"
TARGET_JUSTICE = "brett_kavanaugh"
EXTRA_ISSUE_TAGS = [
    "free speech",
    "professional speech",
    "content discrimination",
    "viewpoint discrimination",
    "nifla",
    "conversion therapy",
    "compelled silence",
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
    "Predecision justice-specific professional-speech context for Justice Kavanaugh. "
    "first_party is Kaley Chiles; second_party is Colorado official Patty Salazar. "
    "For Kavanaugh, frame this as a speech-regulation case with a professional-licensing "
    "overlay, not as ordinary economic or malpractice regulation. The challenged rule "
    "turns on the content and purpose of counseling words: counseling toward one client "
    "goal is forbidden while affirming a different goal remains allowed. A first_party "
    "path is that NIFLA and ordinary First Amendment doctrine reject a broad professional "
    "speech exception, especially where talk therapy is the treatment and the state "
    "burdens one side of a contested moral or religious conversation. This path can be "
    "narrow: states retain power to regulate fraud, abuse, informed consent, and "
    "nonexpressive treatment, but licensing cannot become viewpoint-based compelled "
    "silence. A second_party path is deference to child-protection and healthcare "
    "regulation, but test whether that deference survives when the statutory trigger is "
    "the counseling message itself. Side mapping: first_party means the conversion-therapy "
    "restriction violates or burdens protected speech; second_party means Colorado may "
    "enforce the professional-conduct regulation."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_chiles_kavanaugh_speech_gate.jsonl")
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
        if case_id == CHILES_CASE_ID:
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
                + " Candidate run tests a narrow Kavanaugh professional-speech licensing frame."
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
