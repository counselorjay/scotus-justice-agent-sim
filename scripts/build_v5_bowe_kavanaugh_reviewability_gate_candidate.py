from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BOWE_CASE_ID = "bowe_v_united_states_2026"
TARGET_JUSTICE = "brett_kavanaugh"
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
    "reviewability",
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
    "Predecision Kavanaugh-specific Bowe reviewability context. first_party is Michael "
    "Bowe; second_party is the United States. Treat this as a narrow appellate-jurisdiction "
    "and statutory-channeling question, not as a broad reopening of final criminal judgments. "
    "A first_party path preserves finality while allowing Supreme Court review of legal "
    "gatekeeping rules: most successive Section 2255 applicants still lose, but the Court "
    "can resolve whether courts of appeals are applying the right federal-prisoner standard. "
    "For Kavanaugh, emphasize administrability, hierarchy, and clear statements. Congress "
    "knows how to make decisions unreviewable; absent clear text, do not read AEDPA to make "
    "court-of-appeals authorization decisions categorically immune from certiorari. Also "
    "avoid borrowing state-prisoner habeas repeat-claim limits into Section 2255 without "
    "textual cross-application. A second_party path is finality and anti-repetition, but "
    "test whether that turns a narrow finality rule into review stripping. Side mapping: "
    "first_party means Bowe can avoid the repeat-claim/jurisdictional bars or obtain Supreme "
    "Court review; second_party means the repeat-claim/jurisdictional bars remain in place."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_bowe_kavanaugh_reviewability_gate.jsonl")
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
            row["justice_context"] = {TARGET_JUSTICE: CONTEXT}
            row["prompt_modules"] = ["case_guidance", "case_characterization", "side_mapping"]
            row["prompt_module_exclusions"] = {
                justice: ["case_guidance", "case_characterization", "side_mapping"]
                for justice in sorted(ALL_JUSTICES - {TARGET_JUSTICE})
            }
            row["notes"] = (
                row.get("notes", "")
                + " Candidate run tests a narrow Kavanaugh Bowe reviewability frame."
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
