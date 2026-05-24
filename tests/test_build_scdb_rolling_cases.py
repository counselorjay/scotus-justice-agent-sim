from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_scdb_rolling_cases.py"
    spec = importlib.util.spec_from_file_location("build_scdb_rolling_cases", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_parse_scdb_date_normalizes_month_day_year():
    module = load_script_module()

    assert module.parse_scdb_date("6/20/2019") == "2019-06-20"
    assert module.parse_scdb_date("") == ""


def test_read_scdb_cases_maps_party_winning_to_party_side(tmp_path):
    module = load_script_module()
    path = tmp_path / "scdb.csv"
    path.write_text(
        "caseId,term,docket,caseName,dateDecision,partyWinning,issue,issueArea,caseSource\n"
        "2018-001,2018,17-1,Example v. State,1/2/2019,1,100,1,29\n"
        "2018-002,2018,17-2,State v. Example,1/3/2019,0,200,2,30\n"
        "2018-003,2018,17-3,No Winner,1/4/2019,2,300,3,31\n",
        encoding="utf-8",
    )

    rows = module.read_scdb_cases(path, 2018, 2018)

    assert len(rows) == 2
    assert rows[0]["actual_outcome"] == "first_party"
    assert rows[0]["actual_votes"] == {"case_outcome": "first_party"}
    assert rows[1]["actual_outcome"] == "second_party"
    assert rows[1]["issue_tags"] == ["scdb_issue=200", "scdb_issue_area=2"]
