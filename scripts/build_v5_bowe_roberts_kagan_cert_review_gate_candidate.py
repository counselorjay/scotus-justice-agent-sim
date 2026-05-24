from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BOWE_CASE_ID = "bowe_v_united_states_2026"
TARGET_JUSTICES = {"john_roberts", "elena_kagan"}
EXTRA_ISSUE_TAGS = [
    "aedpa",
    "habeas",
    "section 2255",
    "successive petitions",
    "jurisdiction",
    "collateral review",
    "supreme court review",
    "certiorari",
    "federal prisoner",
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
    "Predecision Bowe certiorari-review context. first_party is Michael Bowe; second_party "
    "is the United States. The question is not whether AEDPA finality matters; it does. "
    "The narrower question is whether a federal-prisoner gatekeeping decision under Section "
    "2255 is insulated from Supreme Court review or barred by a repeat-claim rule borrowed "
    "from a different state-prisoner habeas provision. A first_party path is clear-statement "
    "reviewability: Congress must speak clearly before stripping the Supreme Court's ordinary "
    "certiorari review of important recurring court-of-appeals gatekeeping rulings. Another "
    "first_party path is statutory channeling: AEDPA separates state-prisoner habeas from "
    "federal-prisoner Section 2255, so a rule tied to state habeas should not automatically "
    "cross-apply. A second_party path is finality and anti-repetition, but test whether it "
    "overreads silence into a jurisdiction-stripping rule. Side mapping: first_party means "
    "Bowe can avoid the repeat-claim/jurisdictional bars or obtain Supreme Court review; "
    "second_party means the repeat-claim/jurisdictional bars remain in place."
)


JUSTICE_NOTES = {
    "john_roberts": (
        "For Chief Justice Roberts, emphasize institutional supervision and administrability: "
        "leaving circuit gatekeeping orders unreviewable risks inconsistent national rules "
        "on federal-prisoner access, while recognizing certiorari review does not reopen all "
        "collateral attacks."
    ),
    "elena_kagan": (
        "For Justice Kagan, emphasize statutory precision: do not transfer a state-habeas "
        "repeat-claim bar or review-stripping rule to Section 2255 unless the enacted text "
        "actually does that work."
    ),
}


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_bowe_roberts_kagan_cert_review_gate.jsonl")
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
        if case_id == BOWE_CASE_ID:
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
                + " Candidate run tests a Roberts/Kagan Bowe certiorari-review frame."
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
