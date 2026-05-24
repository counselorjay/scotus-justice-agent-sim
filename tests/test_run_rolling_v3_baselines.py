from __future__ import annotations

import importlib.util
import json
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_rolling_v3_baselines.py"
    spec = importlib.util.spec_from_file_location("run_rolling_v3_baselines", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_summarize_results_identifies_fold_robust_null_beaters():
    module = load_script_module()

    summary = module.summarize_results(
        [
            {"fold_id": "rolling_year_2024", "model": "always_first_party", "correct": 1, "total": 2, "accuracy": 0.5},
            {"fold_id": "rolling_year_2024", "model": "candidate", "correct": 2, "total": 2, "accuracy": 1.0},
            {"fold_id": "rolling_year_2025", "model": "always_first_party", "correct": 1, "total": 2, "accuracy": 0.5},
            {"fold_id": "rolling_year_2025", "model": "candidate", "correct": 2, "total": 2, "accuracy": 1.0},
            {"fold_id": "rolling_year_2024", "model": "mixed", "correct": 2, "total": 2, "accuracy": 1.0},
            {"fold_id": "rolling_year_2025", "model": "mixed", "correct": 1, "total": 2, "accuracy": 0.5},
        ]
    )

    assert summary["aggregate"]["candidate"]["correct"] == 4
    assert summary["fold_deltas_vs_always_first"]["candidate"] == {
        "rolling_year_2024": 1,
        "rolling_year_2025": 1,
    }
    assert summary["promotion_guard"]["robust_null_beaters"] == ["candidate"]


def test_build_case_feature_rows_uses_strict_predecision_scdb_fields():
    module = load_script_module()

    rows = module.build_case_feature_rows(
        [
            {
                "case_id": "case",
                "case_name": "Example",
                "scdb": {
                    "certReason": "2",
                    "partyWinning": "1",
                    "petitioner": "27",
                },
            }
        ]
    )

    assert rows[0]["features"]["scdb_certReason"] == "2"
    assert rows[0]["features"]["scdb_petitioner"] == "27"
    assert "scdb_partyWinning" not in rows[0]["features"]


def test_render_markdown_contains_guard(tmp_path):
    module = load_script_module()
    summary = {
        "aggregate": {"always_first_party": {"accuracy": 0.5, "correct": 1, "total": 2}},
        "fold_deltas_vs_always_first": {},
        "promotion_guard": {
            "robust_null_beaters": [],
            "rule": "candidate must beat always_first_party by at least one vote on every V3 rolling fold",
        },
    }

    path = tmp_path / "summary.md"
    path.write_text(module.render_markdown(summary), encoding="utf-8")

    assert "Promotion Guard" in path.read_text(encoding="utf-8")
    json.dumps(summary)
