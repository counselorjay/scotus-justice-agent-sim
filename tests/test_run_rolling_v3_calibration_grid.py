from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_rolling_v3_calibration_grid.py"
    spec = importlib.util.spec_from_file_location("run_rolling_v3_calibration_grid", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_grid_configs_are_predeclared_and_named_stably():
    module = load_script_module()

    configs = module.grid_configs()

    assert len(configs) == 32
    assert configs[0] == {
        "max_negative_years": 0,
        "min_net_gain": 5,
        "min_positive_years": 2,
        "min_second_party_rate": 0.62,
        "min_support": 20,
        "min_year_support": 4,
    }
    assert "min_second_party_rate-0p62" in module.config_id(configs[0])


def test_summarize_grid_ranks_by_accuracy_and_warns_against_promotion():
    module = load_script_module()
    summary = module.summarize_grid(
        [
            {
                "aggregate": {"correct": 5, "total": 10, "accuracy": 0.5},
                "config": {"a": 1},
                "config_id": "a",
                "fold_deltas_vs_always_first": {"f1": 1},
                "promotion_guard": {"passed": True},
                "switch_count_total": 3,
            },
            {
                "aggregate": {"correct": 4, "total": 10, "accuracy": 0.4},
                "config": {"b": 1},
                "config_id": "b",
                "fold_deltas_vs_always_first": {"f1": -1},
                "promotion_guard": {"passed": False},
                "switch_count_total": 1,
            },
        ],
        {"aggregate": {"always_first_party": {"correct": 4, "total": 10, "accuracy": 0.4}}},
    )

    assert summary["top_results"][0]["config_id"] == "a"
    assert summary["robust_guard_passers"][0]["config_id"] == "a"
    assert "Do not promote" in summary["promotion_note"]
