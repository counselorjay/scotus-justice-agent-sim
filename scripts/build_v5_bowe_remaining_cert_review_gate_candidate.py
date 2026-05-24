from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BOWE_CASE_ID = "bowe_v_united_states_2026"
TARGET_JUSTICES = {"john_roberts", "elena_kagan", "brett_kavanaugh"}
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
    "Predecision Bowe Section 2255/AEDPA reviewability context. first_party is Michael "
    "Bowe; second_party is the United States. This is a statutory channeling and Supreme "
    "Court review case, not a merits decision on the underlying firearm conviction. A "
    "first_party path is that AEDPA uses different provisions for state prisoners and "
    "federal prisoners, so a state-habeas repeat-claim rule should not be imported into "
    "Section 2255 without clear textual direction. A first_party path also protects the "
    "Supreme Court's ordinary certiorari role: recurring federal-prisoner gatekeeping "
    "decisions by courts of appeals should not become categorically unreviewable unless "
    "Congress clearly strips review. A second_party path is finality and anti-repetition, "
    "but test whether that turns AEDPA silence into a jurisdiction-stripping rule and "
    "collapses distinct state and federal prisoner channels. Side mapping: first_party "
    "means Bowe can avoid the repeat-claim/jurisdictional bars or obtain Supreme Court "
    "review; second_party means the repeat-claim/jurisdictional bars remain in place."
)


JUSTICE_NOTES = {
    "john_roberts": (
        "For Chief Justice Roberts, emphasize a narrow institutional rule: certiorari "
        "review of gatekeeping law preserves national uniformity without reopening every "
        "successive collateral attack."
    ),
    "elena_kagan": (
        "For Justice Kagan, emphasize precise statutory separation between state habeas "
        "and federal Section 2255, plus the need for clear text before review stripping."
    ),
    "brett_kavanaugh": (
        "For Justice Kavanaugh, emphasize administrability and appellate hierarchy: finality "
        "is preserved because most prisoners still lose, but the Supreme Court can resolve "
        "recurring circuit-level gatekeeping questions."
    ),
}


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_bowe_remaining_cert_review_gate.jsonl")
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
                + " Candidate run tests remaining Bowe cert-review rows with stronger model."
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
