from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_rolling_v3_calibrated_pockets.py"
    spec = importlib.util.spec_from_file_location("run_rolling_v3_calibrated_pockets", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_year_calibration_counts_positive_and_negative_years():
    module = load_script_module()

    calibration = module.year_calibration(
        {
            "2020": {"second_party": 5, "total": 8},
            "2021": {"second_party": 2, "total": 8},
            "2022": {"second_party": 3, "total": 3},
        },
        min_year_support=4,
    )

    assert calibration["positive_years"] == 1
    assert calibration["negative_years"] == 1
    assert calibration["eligible_years"] == 2


def test_eligible_calibrated_rules_requires_year_stability():
    module = load_script_module()
    cases = []
    for index in range(16):
        cases.append(
            {
                "case_id": f"p{index}",
                "decision_date": "2020-01-01" if index < 8 else "2021-01-01",
                "actual_votes": {"j": "second_party" if index not in {0, 8} else "first_party"},
                "scdb": {"issueArea": "1"},
            }
        )

    rules = module.eligible_calibrated_rules(
        cases,
        min_support=16,
        min_second_party_rate=0.75,
        min_net_gain=8,
        min_positive_years=2,
        max_negative_years=0,
        min_year_support=4,
    )

    assert "justice=j|scdb_issueArea=1" in rules
    assert rules["justice=j|scdb_issueArea=1"]["year_calibration"]["positive_years"] == 2


def test_eligible_calibrated_rules_rejects_negative_year():
    module = load_script_module()
    cases = []
    for index in range(16):
        vote = "second_party"
        if index < 6:
            vote = "first_party"
        cases.append(
            {
                "case_id": f"p{index}",
                "decision_date": "2020-01-01" if index < 8 else "2021-01-01",
                "actual_votes": {"j": vote},
                "scdb": {"issueArea": "1"},
            }
        )

    rules = module.eligible_calibrated_rules(
        cases,
        min_support=16,
        min_second_party_rate=0.6,
        min_net_gain=2,
        min_positive_years=1,
        max_negative_years=0,
        min_year_support=4,
    )

    assert "justice=j|scdb_issueArea=1" not in rules
