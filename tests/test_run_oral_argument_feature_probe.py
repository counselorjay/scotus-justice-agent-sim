from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_oral_argument_feature_probe.py"
    spec = importlib.util.spec_from_file_location("run_oral_argument_feature_probe", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_summarize_reports_fold_and_aggregate_deltas():
    module = load_script_module()
    summary = module.summarize(
        [
            {"candidate": "behavioral_no_oral", "correct": 5, "total": 9, "fold_id": "a"},
            {"candidate": "behavioral_with_oral_v1", "correct": 6, "total": 9, "fold_id": "a"},
            {"candidate": "behavioral_no_oral", "correct": 7, "total": 9, "fold_id": "b"},
            {"candidate": "behavioral_with_oral_v1", "correct": 7, "total": 9, "fold_id": "b"},
        ]
    )

    assert summary["aggregate_delta_with_oral_vs_no_oral"] == 1
    assert summary["fold_deltas_with_oral_vs_no_oral"] == {"a": 1, "b": 0}
    assert summary["promotion_guard"]["passed"] is True
