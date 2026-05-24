from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_portfolio_reliability_selector.py"
    spec = importlib.util.spec_from_file_location("run_portfolio_reliability_selector", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_eligible_requires_support_gain_and_precision():
    module = load_script_module()

    assert module.eligible(
        {"benefit": 7, "harm": 3, "support": 10},
        min_support=10,
        min_net_gain=3,
        min_precision=0.6,
    )
    assert not module.eligible(
        {"benefit": 5, "harm": 4, "support": 9},
        min_support=10,
        min_net_gain=1,
        min_precision=0.5,
    )


def test_global_gate_switches_when_prior_override_stats_are_good():
    module = load_script_module()

    vote, meta = module.select_vote(
        null_row={"predicted_vote": "first_party"},
        portfolio_vote="second_party",
        global_stats={"benefit": 8, "harm": 2, "support": 10},
        segment_stats={},
        min_support=10,
        min_net_gain=3,
        min_precision=0.6,
        mode="global",
    )

    assert vote == "second_party"
    assert meta["reason"] == "global_gate"


def test_segment_gate_uses_best_eligible_segment():
    module = load_script_module()

    vote, meta = module.select_vote(
        null_row={"cohort": "mature", "issue_tags": ["x"], "justice_slug": "j", "predicted_vote": "first_party"},
        portfolio_vote="second_party",
        global_stats={},
        segment_stats={
            "cohort=mature": {"benefit": 4, "harm": 2, "support": 6},
            "justice=j": {"benefit": 8, "harm": 2, "support": 10},
        },
        min_support=6,
        min_net_gain=2,
        min_precision=0.6,
        mode="segment",
    )

    assert vote == "second_party"
    assert meta["segment"] == "justice=j"
