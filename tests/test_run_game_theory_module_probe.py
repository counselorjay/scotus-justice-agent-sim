from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_game_theory_module_probe.py"
    spec = importlib.util.spec_from_file_location("run_game_theory_module_probe", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_pivotal_median_game_pulls_pivotal_justice_toward_case_average():
    module = load_script_module()

    shifted = module.transform_probability(
        "john_roberts",
        probability=0.48,
        case_average=0.62,
        candidate="pivotal_median_game",
    )
    unchanged = module.transform_probability(
        "sonia_sotomayor",
        probability=0.48,
        case_average=0.62,
        candidate="pivotal_median_game",
    )

    assert shifted > unchanged
    assert shifted > 0.5


def test_summarize_identifies_robust_behavioral_beater():
    module = load_script_module()
    summary = module.summarize(
        [
            {"candidate": "behavioral_baseline", "correct": 5, "total": 9, "fold_id": "a"},
            {"candidate": "pivotal_median_game", "correct": 6, "total": 9, "fold_id": "a"},
            {"candidate": "behavioral_baseline", "correct": 7, "total": 9, "fold_id": "b"},
            {"candidate": "pivotal_median_game", "correct": 7, "total": 9, "fold_id": "b"},
        ]
    )

    assert summary["fold_deltas_vs_behavioral"]["pivotal_median_game"] == {"a": 1, "b": 0}
    assert summary["promotion_guard"]["robust_behavioral_beaters"] == ["pivotal_median_game"]
