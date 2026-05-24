from __future__ import annotations

import json
from pathlib import Path


POSTURE_LABELS = {
    "bowe_v_united_states_2026": {
        "first_party": "Vote for Michael Bowe: allow the federal-prisoner repeat-challenge path or Supreme Court review, limiting the government's successive-petition bar arguments.",
        "second_party": "Vote for the United States: apply the repeat-claim/jurisdictional bars and preserve the lower-court refusal to allow Bowe's repeat sentence challenge.",
    },
    "berk_v_choy_2026": {
        "first_party": "Vote for Harold R. Berk: hold that the Delaware affidavit-of-merit dismissal rule need not be enforced in federal diversity court, reviving or preserving Berk's malpractice suit.",
        "second_party": "Vote for Choy and the healthcare defendants: enforce the Delaware affidavit-of-merit rule in federal diversity court and preserve dismissal of Berk's complaint.",
    },
    "chiles_v_salazar_2026": {
        "first_party": "Vote for Kaley Chiles: treat the Colorado conversion-therapy restriction as violating or burdening protected speech by the counselor.",
        "second_party": "Vote for Patty Salazar and Colorado officials: uphold the professional-conduct regulation against the First Amendment challenge.",
    },
    "barrett_v_united_states_2026": {
        "first_party": "Vote for Dwayne Barrett: hold that the single criminal act cannot support convictions under both statutory provisions, narrowing cumulative criminal liability.",
        "second_party": "Vote for the United States: allow separate convictions under both statutory provisions for the same act.",
    },
    "villarreal_v_texas_2026": {
        "first_party": "Vote for David Villarreal: find a Sixth Amendment violation from barring counsel discussion during the overnight break in testimony.",
        "second_party": "Vote for Texas: uphold the trial court's restriction on discussing ongoing testimony during the overnight break.",
    },
    "ellingburg_v_united_states_2026": {
        "first_party": "Vote for Holsey Ellingburg: treat MVRA restitution as penal for Ex Post Facto purposes and limit retroactive enforcement of the later restitution regime.",
        "second_party": "Vote for the United States: treat the restitution enforcement regime as non-penal or otherwise permissible against the Ex Post Facto challenge.",
    },
    "united_states_postal_service_v_konan_2026": {
        "first_party": "Vote for the United States Postal Service: apply the FTCA postal-matter exception to bar Konan's intentional nondelivery claim.",
        "second_party": "Vote for Lebene Konan: allow the FTCA claim to proceed because intentional refusal to deliver mail is not covered by the postal-matter exception.",
    },
    "hain_celestial_group_inc_v_palmquist_2026": {
        "first_party": "Vote for Hain Celestial and corporate defendants: preserve federal jurisdiction or the final judgment despite the diversity/removal defect arguments.",
        "second_party": "Vote for Sarah Palmquist: set aside the federal judgment or allow the amended nondiverse claim to defeat diversity jurisdiction.",
    },
    "cox_communications_inc_v_sony_music_entertainment_2026": {
        "first_party": "Vote for Cox Communications: reject or narrow ISP willful/contributory liability based only on knowledge of users' infringement and failure to terminate access.",
        "second_party": "Vote for Sony Music Entertainment: uphold broad ISP liability for knowing infringement and failure to terminate repeat infringers.",
    },
    "bost_v_illinois_state_board_of_elections_2026": {
        "first_party": "Vote for Michael Bost and candidate/elector plaintiffs: find Article III standing to challenge Illinois's post-Election-Day mail-ballot receipt rule.",
        "second_party": "Vote for the Illinois State Board of Elections: find no Article III standing based on vote dilution or extra campaign-monitoring costs.",
    },
    "case_v_montana_2026": {
        "first_party": "Vote for William Trevor Case: require probable cause or stronger warrant standards before emergency entry into the home.",
        "second_party": "Vote for Montana: allow the emergency entry on less than probable cause under the circumstances described.",
    },
    "the_geo_group_inc_v_menocal_2026": {
        "first_party": "Vote for The GEO Group: allow immediate collateral-order appeal of the denied Yearsley contractor-immunity claim.",
        "second_party": "Vote for Menocal and the detainee class: reject immediate appeal and require GEO to wait for ordinary final-judgment review.",
    },
}


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_side_posture_labels.jsonl")
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        row["side_labels"] = POSTURE_LABELS[row["case_id"]]
        row["notes"] = (
            row.get("notes", "")
            + " Candidate run adds predeclared side/posture labels derived from case facts, questions, and party posture, without using vote outcomes."
        ).strip()
        rows.append(row)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(rows)} cases to {output}")


if __name__ == "__main__":
    main()
