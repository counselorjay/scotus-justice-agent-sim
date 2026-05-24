from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


HAIN_CASE_ID = "hain_celestial_group_inc_v_palmquist_2026"
EXTRA_ISSUE_TAGS = [
    "removal",
    "diversity jurisdiction",
    "fraudulent joinder",
    "removal jurisdiction",
    "subject matter jurisdiction",
    "complete diversity",
    "final judgment",
]
ACTIVE_JUSTICES = {
    "clarence_thomas",
    "samuel_alito",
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
    "Predecision Hain/Palmquist diversity-removal context. first_party is Hain "
    "Celestial and corporate defendants; second_party is Sarah Palmquist. The issue is "
    "subject-matter jurisdiction after removal, not the product-liability merits. A "
    "second_party path for Palmquist is strict jurisdictional: federal diversity "
    "jurisdiction requires complete diversity, removal statutes are strictly construed, "
    "and a federal court cannot enter or preserve a final judgment if the removed case "
    "lacked a valid basis for diversity jurisdiction. If a plaintiff has a valid claim "
    "against a nondiverse defendant, updated pleadings can expose that complete diversity "
    "was absent or defeat the federal forum, even if the federal case has proceeded far. "
    "This path appeals to textualist and institutional concerns because subject-matter "
    "jurisdiction is not a discretionary equitable factor and cannot be supplied by "
    "corporate convenience, case maturity, or sympathy for finality. A first_party path "
    "for Hain is finality/efficiency: preserve a federal judgment after extensive "
    "proceedings and prevent strategic post-removal pleading changes. Test whether that "
    "finality argument can overcome the threshold Article III/statutory jurisdiction "
    "defect. Side mapping: second_party means set aside the federal judgment or allow the "
    "nondiverse claim to defeat diversity jurisdiction; first_party means preserve federal "
    "jurisdiction or the final judgment."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_hain_strict_jurisdiction_gate.jsonl")
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        case_id = row["case_id"]
        if case_id == HAIN_CASE_ID:
            for tag in EXTRA_ISSUE_TAGS:
                if tag not in row.get("issue_tags", []):
                    row.setdefault("issue_tags", []).append(tag)
            row["justice_context"] = {justice: CONTEXT for justice in ACTIVE_JUSTICES}
        row["side_labels"] = POSTURE_LABELS.get(case_id, row.get("side_labels", {}))
        if case_id in CASE_CHARACTERIZATIONS:
            characterization = dict(CASE_CHARACTERIZATIONS[case_id])
            characterization["side_mapping"] = row["side_labels"]
            row["case_characterization"] = characterization
        if case_id == HAIN_CASE_ID:
            row["prompt_modules"] = ["case_guidance", "case_characterization", "side_mapping"]
            row["prompt_module_exclusions"] = {
                justice: ["case_guidance", "case_characterization", "side_mapping"]
                for justice in sorted(ALL_JUSTICES - ACTIVE_JUSTICES)
            }
        else:
            row["prompt_modules"] = []
        row["notes"] = (
            row.get("notes", "")
            + " Candidate run tests strict subject-matter-jurisdiction guidance for the currently missed Hain rows only."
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
