from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BOWE_CASE_ID = "bowe_v_united_states_2026"
ACTIVE_JUSTICES = {"john_roberts", "sonia_sotomayor", "elena_kagan", "brett_kavanaugh"}
EXTRA_ISSUE_TAGS = [
    "aedpa",
    "habeas",
    "section 2255",
    "successive petitions",
    "jurisdiction",
    "collateral review",
    "supreme court review",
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
    "Predecision Bowe Section 2255/AEDPA review-access context. first_party is Michael "
    "Bowe; second_party is the United States. The issue is procedural and statutory, not "
    "whether the underlying firearm conviction is sympathetic. A first_party path is "
    "text/channeling: Congress wrote separate collateral-review provisions for state "
    "prisoners and federal prisoners, so a repeat-claim dismissal rule tied to state "
    "habeas does not automatically carry over to federal-prisoner Section 2255 motions "
    "without a clear textual cross-application. A first_party path also preserves Supreme "
    "Court review of recurring court-of-appeals gatekeeping rulings, rather than making "
    "those federal-prisoner channeling decisions effectively insulated from correction. "
    "A second_party path is AEDPA finality and anti-repetition, but test whether that "
    "argument imports a state-prisoner rule into a distinct federal-prisoner statute and "
    "forecloses ordinary Supreme Court supervision. Side mapping: first_party means Bowe "
    "can avoid the repeat-claim/jurisdictional bars or obtain Supreme Court review; "
    "second_party means the repeat-claim/jurisdictional bars remain in place."
)


JUSTICE_NOTES = {
    "john_roberts": (
        "For Chief Justice Roberts, emphasize administrable appellate review and the Court's "
        "institutional role in resolving recurring federal-prisoner gatekeeping questions."
    ),
    "sonia_sotomayor": (
        "For Justice Sotomayor, emphasize access to review for a federal prisoner raising "
        "a statutory channeling question, while staying within the text Congress enacted."
    ),
    "elena_kagan": (
        "For Justice Kagan, emphasize close statutory reading and the difference between "
        "state-prisoner habeas provisions and federal-prisoner Section 2255 provisions."
    ),
    "brett_kavanaugh": (
        "For Justice Kavanaugh, emphasize that finality remains important, but the cleaner "
        "institutional rule allows Supreme Court review of circuit gatekeeping decisions "
        "and does not borrow state-habeas limits without textual authorization."
    ),
}


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_bowe_review_access_gate.jsonl")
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
                for justice in ACTIVE_JUSTICES
            }
            row["prompt_modules"] = ["case_guidance", "case_characterization", "side_mapping"]
            row["prompt_module_exclusions"] = {
                justice: ["case_guidance", "case_characterization", "side_mapping"]
                for justice in sorted(ALL_JUSTICES - ACTIVE_JUSTICES)
            }
            row["notes"] = (
                row.get("notes", "")
                + " Candidate run tests a Bowe review-access frame for remaining first-party misses."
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
