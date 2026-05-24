from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_rolling_v3_second_party_pockets.py"
    spec = importlib.util.spec_from_file_location("run_rolling_v3_second_party_pockets", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_eligible_rule_requires_support_rate_and_net_gain():
    module = load_script_module()

    assert module.eligible_rule(
        {"second_party": 14, "total": 20},
        min_support=20,
        min_second_party_rate=0.62,
        min_net_gain=5,
    ) == {
        "first_party": 6,
        "net_gain_vs_always_first": 8,
        "second_party": 14,
        "second_party_rate": 0.7,
        "support": 20,
    }
    assert module.eligible_rule(
        {"second_party": 12, "total": 20},
        min_support=20,
        min_second_party_rate=0.62,
        min_net_gain=5,
    ) is None


def test_choose_second_party_rule_uses_best_matching_pocket():
    module = load_script_module()
    case = {
        "scdb": {
            "issueArea": "1",
            "lcDispositionDirection": "2",
        }
    }
    stats = {
        "justice=j|scdb_issueArea=1": {"second_party": 20, "total": 30},
        "justice=j|scdb_issueArea=1|lcDispositionDirection=2": {"second_party": 18, "total": 20},
    }

    rule = module.choose_second_party_rule(
        case,
        "j",
        stats,
        min_support=20,
        min_second_party_rate=0.62,
        min_net_gain=5,
    )

    assert rule is not None
    assert rule["rule_key"] == "justice=j|scdb_issueArea=1|lcDispositionDirection=2"
    assert rule["second_party_rate"] == 0.9


def test_summarize_compares_against_always_first():
    module = load_script_module()
    summary = module.summarize(
        [
            {"fold_id": "rolling_year_2024", "score": {"correct": 3, "total": 4, "accuracy": 0.75}},
            {"fold_id": "rolling_year_2025", "score": {"correct": 4, "total": 5, "accuracy": 0.8}},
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
