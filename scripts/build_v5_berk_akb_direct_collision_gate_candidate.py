from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BERK_CASE_ID = "berk_v_choy_2026"
TARGET_JUSTICES = {"samuel_alito", "brett_kavanaugh", "amy_coney_barrett"}
EXTRA_ISSUE_TAGS = [
    "civil procedure",
    "erie",
    "hanna",
    "federal rules",
    "shady grove",
    "rules enabling act",
    "pleading standards",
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
    "Predecision Berk direct-collision context. first_party is Berk; second_party is Choy "
    "and the healthcare defendants. Frame the case as a Federal Rules/Hanna direct-collision "
    "question, not as a free-floating judgment about state malpractice policy. A first_party "
    "path is that Federal Rules 8, 9, 11, 12, and 56 provide the federal pleading, certification, "
    "dismissal, and testing machinery. A state expert-affidavit filing prerequisite that mandates "
    "dismissal alters that calibrated federal system in diversity court. Under Hanna, Shady Grove, "
    "and the Rules Enabling Act, a valid Federal Rule governs procedure even if the state rule "
    "serves substantive state policy in state court. A second_party path treats the affidavit "
    "requirement as bound up with state-created malpractice rights, but test whether that label "
    "can override a Federal Rule that directly answers the filing/dismissal question. Side mapping: "
    "first_party means the federal-court plaintiff may proceed under the Federal Rules; second_party "
    "means the state affidavit gate controls and dismissal is allowed."
)


JUSTICE_NOTES = {
    "samuel_alito": (
        "For Justice Alito, emphasize federal procedural uniformity and the direct collision "
        "with the Rules rather than sympathy for malpractice-screening policy. The state can "
        "enforce its substantive standard, but federal pleading mechanics remain federal."
    ),
    "brett_kavanaugh": (
        "For Justice Kavanaugh, emphasize administrability: federal courts need a predictable "
        "national pleading and dismissal system. If a state certificate rule changes when a "
        "complaint can be dismissed, it collides with the Federal Rules' calibrated sequence."
    ),
    "amy_coney_barrett": (
        "For Justice Barrett, emphasize the text and structure of the Federal Rules and the "
        "Rules Enabling Act. The question is whether the federal rule answers the procedural "
        "issue; state policy cannot recharacterize a filing prerequisite into a controlling "
        "federal pleading rule."
    ),
}


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_berk_akb_direct_collision_gate.jsonl")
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
        if case_id == BERK_CASE_ID:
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
                + " Candidate run tests narrow Alito/Kavanaugh/Barrett Federal Rules direct-collision frames."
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
