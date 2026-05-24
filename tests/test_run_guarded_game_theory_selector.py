from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_guarded_game_theory_selector.py"
    spec = importlib.util.spec_from_file_location("run_guarded_game_theory_selector", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_choose_candidate_requires_prior_segment_gain():
    module = load_script_module()
    baseline = {
        "case_id": "case_1",
        "cohort": "current",
        "issue_tags": ["speech"],
        "justice_slug": "john_roberts",
        "predicted_vote": "first_party",
    }
    candidate_row = {"predicted_vote": "second_party"}
    segment_stats = {
        "justice=john_roberts": {
            "minimax_regret": {"benefit": 8, "harm": 2, "support": 10}
        }
    }

    vote, selected = module.choose_candidate(
        baseline,
        {"minimax_regret": {("case_1", "john_roberts"): candidate_row}},
        ("case_1", "john_roberts"),
        segment_stats,
        ["minimax_regret"],
        {},
        min_support=10,
        min_net_gain=4,
        min_precision=0.7,
    )

    assert vote == "second_party"
    assert selected["candidate"] == "minimax_regret"


def test_summarize_guard_fails_on_negative_fold():
    module = load_script_module()
    maps = {
        "rolling_year_2020": {
            "behavioral_baseline": {
                ("a", "j"): {
                    "actual_vote": "first_party",
                    "case_id": "a",
                    "cohort": "current",
                    "correct": True,
                    "issue_tags": [],
                    "justice_slug": "j",
                    "predicted_vote": "first_party",
                }
            }
        },
        "rolling_year_2021": {
            "behavioral_baseline": {
                ("b", "j"): {
                    "actual_vote": "first_party",
                    "case_id": "b",
                    "cohort": "current",
                    "correct": True,
                    "issue_tags": [],
                    "justice_slug": "j",
                    "predicted_vote": "first_party",
                }
            }
        },
    }
    summary = module.summarize(
        [
            {"fold_id": "rolling_year_2020", "correct": 1, "total": 1, "switch_count": 0},
            {"fold_id": "rolling_year_2021", "correct": 0, "total": 1, "switch_count": 1},
        ],
        maps,
        ["rolling_year_2020", "rolling_year_2021"],
    )

    assert summary["aggregate"]["guarded_game_theory_selector"]["delta_vs_behavioral"] == -1
    assert summary["promotion_guard"]["passed"] is False
