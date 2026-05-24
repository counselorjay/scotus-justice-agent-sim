from __future__ import annotations

import json
from pathlib import Path

from build_v5_side_posture_candidate import POSTURE_LABELS


CASE_CHARACTERIZATIONS = {
    "bowe_v_united_states_2026": {
        "primary_doctrine": "Federal postconviction review and restrictions on repeat collateral attacks.",
        "procedural_posture": "Federal prisoner seeking review after successive authorization denials.",
        "decision_axis": "Finality and jurisdictional gatekeeping versus parity with state-prisoner habeas limits.",
        "likely_vote_hinge": "Whether the state-prisoner repeat-claim rule carries over to section 2255 and whether appellate gatekeeping decisions are reviewable.",
        "relevant_frameworks": ["AEDPA", "section 2255", "successive petitions", "jurisdictional reviewability"],
        "likely_traps": [
            "Do not assume sympathy with a Davis-type underlying claim answers the procedural gatekeeping question.",
            "Separate the repeat-claim bar from Supreme Court jurisdiction to review authorization denials.",
        ],
    },
    "berk_v_choy_2026": {
        "primary_doctrine": "Erie, Hanna, Federal Rules conflict analysis, and state medical-malpractice screening laws.",
        "procedural_posture": "Federal diversity malpractice suit dismissed for failure to file a Delaware affidavit of merit.",
        "decision_axis": "State substantive gatekeeping requirement versus federal pleading and case-management rules.",
        "likely_vote_hinge": "Whether the affidavit rule directly collides with the Federal Rules or is a substantive condition federal diversity courts must honor.",
        "relevant_frameworks": ["Erie", "Hanna", "Shady Grove", "Rules Enabling Act", "Federal Rules 8, 9, 11, 12, and 56"],
        "likely_traps": [
            "Do not treat the state policy label as dispositive if the Federal Rules answer the procedural question.",
            "Distinguish expert-screening statutes from ordinary pleading sufficiency.",
        ],
    },
    "chiles_v_salazar_2026": {
        "primary_doctrine": "First Amendment treatment of professional speech and professional conduct regulation.",
        "procedural_posture": "Counselor challenges a state conversion-therapy restriction before enforcement or after lower-court rejection.",
        "decision_axis": "Speech restriction versus regulation of licensed professional conduct with incidental speech effects.",
        "likely_vote_hinge": "Whether counseling speech in a therapeutic setting receives ordinary content-based speech scrutiny or deferential professional-regulation treatment.",
        "relevant_frameworks": ["NIFLA", "content-based regulation", "professional speech", "licensed conduct"],
        "likely_traps": [
            "Do not collapse all professional-client conversation into unprotected conduct.",
            "Do not ignore the state's minor-protection and licensing interests.",
        ],
    },
    "barrett_v_united_states_2026": {
        "primary_doctrine": "Double jeopardy, cumulative punishment, and statutory unit-of-prosecution analysis.",
        "procedural_posture": "Criminal defendant challenges two convictions arising from one act.",
        "decision_axis": "Single act and merger concerns versus congressional authorization for separate offenses.",
        "likely_vote_hinge": "Whether the statutes require distinct elements or clearly authorize cumulative punishment.",
        "relevant_frameworks": ["Blockburger", "double jeopardy", "unit of prosecution", "statutory elements"],
        "likely_traps": [
            "Do not decide only from intuitive fairness about one act.",
            "Ask whether Congress made separate punishments available for distinct statutory elements.",
        ],
    },
    "villarreal_v_texas_2026": {
        "primary_doctrine": "Sixth Amendment right to counsel during trial recesses.",
        "procedural_posture": "State criminal defendant challenges a court order barring consultation during an overnight break.",
        "decision_axis": "Counsel access during trial versus court authority to protect ongoing testimony from coaching.",
        "likely_vote_hinge": "Whether the restriction is materially closer to a total overnight consultation ban or a narrower testimony-protection order.",
        "relevant_frameworks": ["Geders", "Perry", "right to counsel", "trial management"],
        "likely_traps": [
            "Distinguish consultation about ongoing testimony from broader defense consultation.",
            "Avoid assuming all recess limits are categorically forbidden.",
        ],
    },
    "ellingburg_v_united_states_2026": {
        "primary_doctrine": "Ex Post Facto limits and whether criminal restitution is punitive.",
        "procedural_posture": "Criminal defendant challenges retroactive application or enforcement of MVRA restitution.",
        "decision_axis": "Restitution as punishment versus compensatory civil remedy attached to a criminal judgment.",
        "likely_vote_hinge": "Whether the MVRA regime is sufficiently penal in purpose or effect for Ex Post Facto analysis.",
        "relevant_frameworks": ["Ex Post Facto Clause", "MVRA", "punitive effects", "restitution enforcement"],
        "likely_traps": [
            "Do not equate every criminal-judgment consequence with punishment for every constitutional purpose.",
            "Do not ignore the statute's placement in the criminal sentencing process.",
        ],
    },
    "united_states_postal_service_v_konan_2026": {
        "primary_doctrine": "Federal Tort Claims Act exceptions for postal matters.",
        "procedural_posture": "FTCA claim over alleged intentional refusal to deliver mail.",
        "decision_axis": "Broad postal-matter exception versus narrow reading for lost, miscarried, or negligently transmitted mail.",
        "likely_vote_hinge": "Whether intentional nondelivery is within the statutory exception or outside it because it is not ordinary postal loss or delay.",
        "relevant_frameworks": ["FTCA", "postal exception", "sovereign immunity", "intentional nondelivery"],
        "likely_traps": [
            "Separate waiver scope from merits sympathy for alleged government misconduct.",
            "Pay close attention to the exception's nouns and causal framing.",
        ],
    },
    "hain_celestial_group_inc_v_palmquist_2026": {
        "primary_doctrine": "Diversity jurisdiction, removal defects, and final-judgment consequences.",
        "procedural_posture": "Challenge to a federal final judgment after alleged lack of complete diversity or removal defect.",
        "decision_axis": "Preserving final judgments versus enforcing subject-matter jurisdiction limits.",
        "likely_vote_hinge": "Whether the defect was cured, waived, procedural, or a true jurisdictional defect requiring vacatur.",
        "relevant_frameworks": ["complete diversity", "removal", "Caterpillar", "final judgment", "jurisdictional defect"],
        "likely_traps": [
            "Do not treat all removal mistakes as automatically voiding final judgments.",
            "Do not confuse waivable procedural defects with nonwaivable subject-matter jurisdiction.",
        ],
    },
    "cox_communications_inc_v_sony_music_entertainment_2026": {
        "primary_doctrine": "Secondary copyright liability and ISP repeat-infringer obligations.",
        "procedural_posture": "ISP challenges contributory or willful liability based on user infringement notices.",
        "decision_axis": "Knowledge plus failure to terminate access versus excessive expansion of internet intermediary liability.",
        "likely_vote_hinge": "What evidence is required to show materially contributing to infringement and willfulness.",
        "relevant_frameworks": ["contributory infringement", "willfulness", "DMCA safe harbor concepts", "repeat infringers"],
        "likely_traps": [
            "Do not equate generalized notice with item-specific liability without analyzing the required mental state.",
            "Do not let safe-harbor terminology replace the elements of common-law secondary liability.",
        ],
    },
    "bost_v_illinois_state_board_of_elections_2026": {
        "primary_doctrine": "Article III standing for candidates and voters challenging election rules.",
        "procedural_posture": "Federal candidates and electors challenge post-Election-Day mail-ballot receipt rules.",
        "decision_axis": "Concrete campaign or vote-dilution injury versus generalized election-law grievance.",
        "likely_vote_hinge": "Whether monitoring costs and alleged dilution are self-inflicted or sufficiently concrete and particularized.",
        "relevant_frameworks": ["Lujan", "TransUnion", "candidate standing", "vote dilution", "election administration"],
        "likely_traps": [
            "Do not skip injury-in-fact just because election rules are politically salient.",
            "Distinguish candidate resource costs from ideological disagreement with ballot-counting rules.",
        ],
    },
    "case_v_montana_2026": {
        "primary_doctrine": "Fourth Amendment emergency-aid or exigent-circumstances entry into a home.",
        "procedural_posture": "Criminal defendant challenges warrantless home entry based on less than probable cause.",
        "decision_axis": "Home-entry warrant protection versus emergency aid and objectively reasonable response.",
        "likely_vote_hinge": "Whether emergency-aid entry requires probable cause or a lower objectively reasonable basis.",
        "relevant_frameworks": ["Brigham City", "Michigan v. Fisher", "Caniglia", "exigent circumstances", "home entry"],
        "likely_traps": [
            "Do not import ordinary law-enforcement probable cause if the doctrine is emergency aid.",
            "Do not ignore the special Fourth Amendment protection for the home.",
        ],
    },
    "the_geo_group_inc_v_menocal_2026": {
        "primary_doctrine": "Collateral order doctrine and appealability of Yearsley contractor-immunity denials.",
        "procedural_posture": "Government contractor seeks immediate appeal from denial of derivative immunity.",
        "decision_axis": "Immunity from suit and irreparable loss versus narrow final-judgment rule.",
        "likely_vote_hinge": "Whether Yearsley protection is an immunity from suit comparable to qualified immunity for collateral-order purposes.",
        "relevant_frameworks": ["Cohen", "collateral order doctrine", "Yearsley", "final judgment rule", "derivative sovereign immunity"],
        "likely_traps": [
            "Do not assume every defense labeled immunity permits interlocutory appeal.",
            "Distinguish immunity from liability from immunity from the burdens of litigation.",
        ],
    },
}


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_case_characterization.jsonl")
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        case_id = row["case_id"]
        row["side_labels"] = POSTURE_LABELS.get(case_id, row.get("side_labels", {}))
        row["case_characterization"] = CASE_CHARACTERIZATIONS[case_id]
        row["case_characterization"]["side_mapping"] = row["side_labels"]
        row["notes"] = (
            row.get("notes", "")
            + " Candidate run adds predeclared case-characterization modules derived from case facts, questions, side posture, and pre-decision doctrine framing, without using vote outcomes."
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
