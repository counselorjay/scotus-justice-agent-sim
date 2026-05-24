from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BERK_CASE_ID = "berk_v_choy_2026"
EXTRA_ISSUE_TAGS = [
    "erie",
    "hanna",
    "shady grove",
    "rules enabling act",
    "federal rules",
    "pleading standards",
    "diversity jurisdiction",
]
ACTIVE_JUSTICES = {
    "john_roberts",
    "samuel_alito",
    "neil_gorsuch",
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
    "Predecision Berk Federal Rules/direct-collision context. first_party is Harold "
    "Berk; second_party is Wilson Choy and the healthcare defendants. The case is not "
    "about whether Delaware may require an affidavit of merit in state court, and not "
    "about whether malpractice screening is wise. The federal-court question is whether "
    "a state affidavit-at-complaint dismissal rule can add a mandatory pleading/filing "
    "prerequisite in a federal diversity action. A first_party path for Berk is Rules "
    "Enabling Act/Hanna/Shady Grove textualism: Federal Rules 8, 9, 11, 12, and 56 "
    "occupy the federal procedure for pleading, certifying, challenging, and testing a "
    "complaint. If a plaintiff files a complaint that satisfies the Federal Rules, a state "
    "rule requiring dismissal for lack of an extra expert affidavit changes the federal "
    "pleading gate and conflicts with the Federal Rules' calibrated system. Under Hanna "
    "and Shady Grove, a valid Federal Rule controls even in diversity when it answers the "
    "procedural question. This path can appeal to textualist and conservative justices "
    "because it enforces the nationally uniform Federal Rules rather than letting state "
    "law alter federal pleading mechanics. A second_party path for Choy is Erie/substantive: "
    "the affidavit requirement is bound up with Delaware malpractice liability and "
    "discourages forum shopping. Test whether that characterization is strong enough when "
    "the remedy is dismissal for a missing document at the complaint stage, the precise "
    "domain already governed by the Federal Rules. Side mapping: first_party revives or "
    "preserves Berk's federal suit; second_party preserves dismissal for failure to file "
    "the affidavit."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_berk_direct_collision_gate.jsonl")
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        case_id = row["case_id"]
        if case_id == BERK_CASE_ID:
            for tag in EXTRA_ISSUE_TAGS:
                if tag not in row.get("issue_tags", []):
                    row.setdefault("issue_tags", []).append(tag)
            row["justice_context"] = {justice: CONTEXT for justice in ACTIVE_JUSTICES}
        row["side_labels"] = POSTURE_LABELS.get(case_id, row.get("side_labels", {}))
        if case_id in CASE_CHARACTERIZATIONS:
            characterization = dict(CASE_CHARACTERIZATIONS[case_id])
            characterization["side_mapping"] = row["side_labels"]
            row["case_characterization"] = characterization
        if case_id == BERK_CASE_ID:
            row["prompt_modules"] = ["case_guidance", "case_characterization", "side_mapping"]
            row["prompt_module_exclusions"] = {
                justice: ["case_guidance", "case_characterization", "side_mapping"]
                for justice in sorted(ALL_JUSTICES - ACTIVE_JUSTICES)
            }
        else:
            row["prompt_modules"] = []
        row["notes"] = (
            row.get("notes", "")
            + " Candidate run tests Federal Rules/direct-collision guidance for the currently missed Berk rows only."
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
