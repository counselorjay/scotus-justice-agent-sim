from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BOWE_CASE_ID = "bowe_v_united_states_2026"
EXTRA_ISSUE_TAGS = [
    "aedpa",
    "habeas",
    "section 2255",
    "successive petitions",
    "jurisdiction",
    "collateral review",
]
ACTIVE_JUSTICES = {"neil_gorsuch"}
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
    "Predecision Bowe AEDPA/successive-petition context. first_party is Michael Bowe; "
    "second_party is the United States. The issue is procedural and statutory, not "
    "whether Bowe's firearm conviction is morally sympathetic. The questions are whether "
    "a repeat-claim dismissal rule written for state-prisoner habeas petitions carries "
    "over to federal-prisoner Section 2255 motions, and whether the Supreme Court can "
    "review court-of-appeals gatekeeping decisions on repeat federal-prisoner challenges. "
    "A first_party path for Bowe is text/channeling: Congress used different provisions "
    "for state prisoners and federal prisoners; a rule expressly tied to state-prisoner "
    "habeas should not automatically bar federal-prisoner Section 2255 claims unless the "
    "text clearly cross-applies it. Preserving Supreme Court review can also fit ordinary "
    "appellate-supervision and error-correction principles for recurring AEDPA gatekeeping "
    "questions. A second_party path for the United States is gatekeeping/finality: AEDPA "
    "tightly limits repetitive collateral attacks, authorization denials are not ordinary "
    "merits decisions, and courts should not create review routes that undermine finality. "
    "Side mapping: first_party means Bowe can avoid the repeat-claim/jurisdictional bars "
    "or obtain Supreme Court review; second_party means the repeat-claim/jurisdictional "
    "bars remain in place. For Gorsuch, distinguish sympathy for Johnson/Davis claims from "
    "jurisdiction: a formal reading of AEDPA gatekeeping and finality can support the "
    "second_party path."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_bowe_gorsuch_aedpa_gate.jsonl")
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        case_id = row["case_id"]
        if case_id == BOWE_CASE_ID:
            for tag in EXTRA_ISSUE_TAGS:
                if tag not in row.get("issue_tags", []):
                    row.setdefault("issue_tags", []).append(tag)
            row["justice_context"] = {justice: CONTEXT for justice in ACTIVE_JUSTICES}
        row["side_labels"] = POSTURE_LABELS.get(case_id, row.get("side_labels", {}))
        if case_id in CASE_CHARACTERIZATIONS:
            characterization = dict(CASE_CHARACTERIZATIONS[case_id])
            characterization["side_mapping"] = row["side_labels"]
            row["case_characterization"] = characterization
        if case_id == BOWE_CASE_ID:
            row["prompt_modules"] = ["case_guidance", "case_characterization", "side_mapping"]
            row["prompt_module_exclusions"] = {
                justice: ["case_guidance", "case_characterization", "side_mapping"]
                for justice in sorted(ALL_JUSTICES - ACTIVE_JUSTICES)
            }
        else:
            row["prompt_modules"] = []
        row["notes"] = (
            row.get("notes", "")
            + " Candidate run tests AEDPA/successive-petition guidance for Bowe/Gorsuch only."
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
