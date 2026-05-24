from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_rolling_v3_structured_sweep.py"
    spec = importlib.util.spec_from_file_location("run_rolling_v3_structured_sweep", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_summarize_results_uses_always_first_fold_guard():
    module = load_script_module()
    baseline = {
        "folds": {
            "rolling_year_2024": {"always_first_party": {"correct": 1}},
            "rolling_year_2025": {"always_first_party": {"correct": 2}},
        }
    }

    summary = module.summarize_results(
        [
            {"candidate": "full", "fold_id": "rolling_year_2024", "correct": 2, "total": 3, "accuracy": 2 / 3},
            {"candidate": "full", "fold_id": "rolling_year_2025", "correct": 3, "total": 4, "accuracy": 3 / 4},
            {"candidate": "mixed", "fold_id": "rolling_year_2024", "correct": 2, "total": 3, "accuracy": 2 / 3},
            {"candidate": "mixed", "fold_id": "rolling_year_2025", "correct": 1, "total": 4, "accuracy": 1 / 4},
        ],
        baseline,
    )

    assert summary["aggregate"]["full"]["correct"] == 5
    assert summary["fold_deltas_vs_always_first"]["full"] == {
        "rolling_year_2024": 1,
        "rolling_year_2025": 1,
    }
    assert summary["promotion_guard"]["robust_null_beaters"] == ["full"]


def test_render_markdown_reports_robust_null_beaters():
    module = load_script_module()
    text = module.render_markdown(
        {
            "aggregate": {"full": {"accuracy": 0.75, "correct": 3, "total": 4}},
            "fold_deltas_vs_always_first": {"full": {"rolling_year_2025": 1}},
            "promotion_guard": {
                "robust_null_beaters": ["full"],
                "rule": "candidate must beat always_first_party by at least one vote on every V3 rolling fold",
            },
        }
    )

    assert "`full`: 3/4" in text
    assert "Robust null beaters: `full`." in text
