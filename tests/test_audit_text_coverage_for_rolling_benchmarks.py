from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "audit_text_coverage_for_rolling_benchmarks.py"
    spec = importlib.util.spec_from_file_location("audit_text_coverage_for_rolling_benchmarks", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_normalize_docket_removes_punctuation():
    module = load_script_module()

    assert module.normalize_docket("No. 23-191") == "23191"


def test_summarize_benchmark_matches_predecision_text_by_docket():
    module = load_script_module()
    cases = [
        {
            "case_id": "case",
            "case_name": "Example",
            "decision_date": "2024-06-01",
            "docket_number": "23-191",
        }
    ]
    text_by_docket = module.index_text_manifest(
        [
            {
                "case_id": "other",
                "docket_number": "23-191",
                "event_date": "May 1 2024",
                "extract_status": "ok",
                "role": "merits_brief_petitioner",
                "text_char_count": 100,
            },
            {
                "case_id": "other",
                "docket_number": "23-191",
                "event_date": "Jul 1 2024",
                "extract_status": "ok",
                "role": "merits_brief_respondent",
                "text_char_count": 100,
            },
        ]
    )

    summary = module.summarize_benchmark("sample", cases, text_by_docket)

    assert summary["matched_case_count"] == 1
    assert summary["cases_with_any_merits"] == 1
    assert summary["cases_with_merits_pair"] == 0
    assert summary["needs_merits_pair_collection_count"] == 1
    assert summary["role_counts"] == {"merits_brief_petitioner": 1}


def test_summarize_benchmark_reports_unmatched_cases():
    module = load_script_module()

    summary = module.summarize_benchmark(
        "sample",
        [{"case_id": "case", "case_name": "Example", "decision_date": "2024-06-01", "docket_number": "1-1"}],
        {},
    )

    assert summary["matched_case_count"] == 0
    assert summary["unmatched_case_count"] == 1
    assert summary["needs_text_collection_count"] == 1
