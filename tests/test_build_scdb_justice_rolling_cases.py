from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_scdb_justice_rolling_cases.py"
    spec = importlib.util.spec_from_file_location("build_scdb_justice_rolling_cases", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_vote_side_from_majority_maps_winner_and_dissent():
    module = load_script_module()

    assert module.vote_side_from_majority("1", "2") == "first_party"
    assert module.vote_side_from_majority("1", "1") == "second_party"
    assert module.vote_side_from_majority("0", "2") == "second_party"
    assert module.vote_side_from_majority("0", "1") == "first_party"
    assert module.vote_side_from_majority("2", "2") is None


def test_read_scdb_justice_cases_groups_current_justice_votes(tmp_path):
    module = load_script_module()
    path = tmp_path / "justice.csv"
    path.write_text(
        "caseId,term,docket,caseName,dateDecision,partyWinning,justiceName,majority,issue,issueArea,caseSource\n"
        "2018-001,2018,17-1,Example v. State,1/2/2019,1,JGRoberts,2,100,1,29\n"
        "2018-001,2018,17-1,Example v. State,1/2/2019,1,CThomas,1,100,1,29\n"
        "2018-001,2018,17-1,Example v. State,1/2/2019,1,SGBreyer,2,100,1,29\n",
        encoding="utf-8",
    )

    rows = module.read_scdb_justice_cases(path, 2018, 2018)

    assert len(rows) == 1
    assert rows[0]["actual_votes"] == {
        "clarence_thomas": "second_party",
        "john_roberts": "first_party",
    }
    assert rows[0]["participating_justices"] == ["clarence_thomas", "john_roberts"]
