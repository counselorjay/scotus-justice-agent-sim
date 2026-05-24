from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_text_collection_targets.py"
    spec = importlib.util.spec_from_file_location("build_text_collection_targets", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_target_rows_extracts_missing_text_targets():
    module = load_script_module()
    audit = {
        "benchmarks": [
            {
                "benchmark": "v3",
                "needs_text_collection": [
                    {"case_id": "a", "case_name": "A", "decision_date": "2024-01-01", "docket_number": "1-1"},
                    {"case_id": "missing_docket", "docket_number": ""},
                ],
            }
        ]
    }

    rows = module.target_rows(audit, "v3")

    assert rows == [
        {
            "case_id": "a",
            "case_name": "A",
            "decision_date": "2024-01-01",
            "docket_number": "1-1",
            "target_reason": "missing_text",
            "target_source_benchmark": "v3",
        }
    ]


def test_target_rows_extracts_missing_merits_pair_targets():
    module = load_script_module()
    audit = {
        "benchmarks": [
            {
                "benchmark": "v3",
                "needs_merits_pair_collection": [
                    {"case_id": "a", "case_name": "A", "decision_date": "2024-01-01", "docket_number": "1-1"}
                ],
            }
        ]
    }

    rows = module.target_rows(audit, "v3", "missing_merits_pair")

    assert rows[0]["target_reason"] == "missing_merits_pair"


def test_target_rows_rejects_unknown_benchmark():
    module = load_script_module()

    try:
        module.target_rows({"benchmarks": []}, "v3")
    except ValueError as exc:
        assert "Benchmark not found" in str(exc)
    else:
        raise AssertionError("Expected ValueError")
