from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_rolling_v3_guarded_selector.py"
    spec = importlib.util.spec_from_file_location("run_rolling_v3_guarded_selector", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_eligible_rule_score_requires_support_precision_and_gain():
    module = load_script_module()

    assert module.eligible_rule_score(
        {"benefit": 8, "harm": 2, "support": 10},
        min_support=10,
        min_precision=0.7,
        min_net_gain=3,
    ) == {
        "benefit": 8,
        "harm": 2,
        "net_gain": 6,
        "precision": 0.8,
        "support": 10,
    }
    assert module.eligible_rule_score(
        {"benefit": 6, "harm": 4, "support": 10},
        min_support=10,
        min_precision=0.7,
        min_net_gain=3,
    ) is None


def test_choose_switch_prefers_best_eligible_rule():
    module = load_script_module()
    null_row = {"case_id": "c", "justice_slug": "j", "predicted_vote": "first_party"}
    candidate_rows = {
        "weak": {
            ("c", "j"): {
                "case_id": "c",
                "justice_slug": "j",
                "predicted_vote": "second_party",
                "issue_tags": ["x"],
                "confidence": 0.7,
            }
        },
        "strong": {
            ("c", "j"): {
                "case_id": "c",
                "justice_slug": "j",
                "predicted_vote": "second_party",
                "issue_tags": ["x"],
                "confidence": 0.7,
            }
        },
    }
    history = {
        "candidate=weak": {"benefit": 8, "harm": 2, "support": 10},
        "candidate=strong": {"benefit": 12, "harm": 2, "support": 14},
    }

    candidate, row, rule = module.choose_switch(
        candidate_rows,
        ("c", "j"),
        null_row,
        history,
        min_support=10,
        min_precision=0.7,
        min_net_gain=3,
    )

    assert candidate == "strong"
    assert row["predicted_vote"] == "second_party"
    assert rule["net_gain"] == 10


def test_summarize_reports_fold_guard():
    module = load_script_module()
    summary = module.summarize(
        [
            {"fold_id": "rolling_year_2024", "score": {"correct": 3, "total": 4, "accuracy": 0.75}},
            {"fold_id": "rolling_year_2025", "score": {"correct": 4, "total": 4, "accuracy": 1.0}},
        ],
        {
            "folds": {
                "rolling_year_2024": {"always_first_party": {"correct": 2}},
                "rolling_year_2025": {"always_first_party": {"correct": 3}},
            }
        },
    )

    assert summary["aggregate"]["correct"] == 7
    assert summary["fold_deltas_vs_always_first"] == {
        "rolling_year_2024": 1,
        "rolling_year_2025": 1,
    }
    assert summary["promotion_guard"]["passed"] is True
