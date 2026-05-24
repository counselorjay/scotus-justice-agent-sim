from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


VILLARREAL_CASE_ID = "villarreal_v_texas_2026"
EXTRA_ISSUE_TAGS = [
    "sixth amendment",
    "right to counsel",
    "trial management",
    "witness coaching",
    "ongoing testimony",
]
ACTIVE_JUSTICES = {
    "sonia_sotomayor",
    "neil_gorsuch",
    "ketanji_brown_jackson",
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
    "Predecision Villarreal limited-no-conferral context. first_party is David Asa "
    "Villarreal; second_party is Texas. The issue is not a total denial of counsel and "
    "not a ban on all overnight consultation. The trial judge allowed counsel to discuss "
    "other trial-related matters, but barred discussion of Villarreal's ongoing testimony "
    "while direct examination was still in progress. A second_party path for Texas is "
    "trial-management and anti-coaching: Geders/Perry-style consultation cases distinguish "
    "broad bans on attorney access from narrower restrictions designed to protect ongoing "
    "testimony from coaching or alteration. When the defendant is mid-testimony, the court "
    "may preserve the integrity of that testimony by limiting discussion of the testimony "
    "itself, especially where other attorney-client consultation remains available and "
    "counsel objected but proceeded. This path can appeal even to criminal-procedure-sensitive "
    "justices because it protects cross-examination/truth-seeking without denying counsel "
    "generally. A first_party path for Villarreal is Sixth Amendment access: an overnight "
    "recess is a meaningful period when lawyer-client consultation is normally protected, "
    "and testimony-related advice can be inseparable from defense strategy. Test whether "
    "that right is limited when the testimony is already underway and the restriction is "
    "tailored only to the ongoing testimony. Side mapping: second_party means no Sixth "
    "Amendment violation and Texas keeps the conviction; first_party means the no-conferral "
    "order violates the right to counsel."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_villarreal_limited_no_conferral_gate.jsonl")
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        case_id = row["case_id"]
        if case_id == VILLARREAL_CASE_ID:
            for tag in EXTRA_ISSUE_TAGS:
                if tag not in row.get("issue_tags", []):
                    row.setdefault("issue_tags", []).append(tag)
            row["justice_context"] = {justice: CONTEXT for justice in ACTIVE_JUSTICES}
        row["side_labels"] = POSTURE_LABELS.get(case_id, row.get("side_labels", {}))
        if case_id in CASE_CHARACTERIZATIONS:
            characterization = dict(CASE_CHARACTERIZATIONS[case_id])
            characterization["side_mapping"] = row["side_labels"]
            row["case_characterization"] = characterization
        if case_id == VILLARREAL_CASE_ID:
            row["prompt_modules"] = ["case_guidance", "case_characterization", "side_mapping"]
            row["prompt_module_exclusions"] = {
                justice: ["case_guidance", "case_characterization", "side_mapping"]
                for justice in sorted(ALL_JUSTICES - ACTIVE_JUSTICES)
            }
        else:
            row["prompt_modules"] = []
        row["notes"] = (
            row.get("notes", "")
            + " Candidate run tests limited no-conferral trial-management guidance for the currently missed Villarreal rows only."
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
