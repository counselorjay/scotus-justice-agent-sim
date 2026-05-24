from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "audit_text_coverage_skew.py"
    spec = importlib.util.spec_from_file_location("audit_text_coverage_skew", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_skew_summary_groups_without_vote_labels():
    module = load_script_module()
    cases = [
        {
            "case_id": "case_1",
            "case_name": "A v. B",
            "decision_date": "2024-06-01",
            "docket_number": "23-1",
            "participating_justices": ["justice_a", "justice_b"],
            "scdb": {"issueArea": "1", "term": "2023"},
        },
        {
            "case_id": "case_2",
            "case_name": "C v. D",
            "decision_date": "2024-06-02",
            "docket_number": "23-2",
            "participating_justices": ["justice_a"],
            "scdb": {"issueArea": "2", "term": "2023"},
        },
    ]
    text_by_docket = module.index_text_manifest(
        [
            {
                "docket_number": "23-1",
                "event_date": "May 1 2024",
                "extract_status": "ok",
                "role": "merits_brief_petitioner",
                "text_char_count": 100,
            },
            {
                "docket_number": "23-1",
                "event_date": "May 2 2024",
                "extract_status": "ok",
                "role": "merits_brief_respondent",
                "text_char_count": 200,
            },
            {
                "docket_number": "23-2",
                "event_date": "June 3 2024",
                "extract_status": "ok",
                "role": "merits_brief_petitioner",
                "text_char_count": 300,
            },
        ]
    )

    summary = module.build_summary(
        benchmark_name="demo",
        cases=cases,
        text_by_docket=text_by_docket,
        min_group_cases=1,
        min_merits_pair_rate=0.75,
    )

    assert summary["overall"]["case_count"] == 2
    assert summary["overall"]["matched_case_count"] == 1
    assert summary["overall"]["merits_pair_count"] == 1
    assert summary["overall"]["text_char_count"] == 300
    assert summary["by_term"][0]["group"] == "2023"
    assert summary["by_justice"][0]["group"] == "justice_a"
    assert summary["side_balance"]["petitioner_merits_count"] == 1
    assert summary["side_balance"]["respondent_merits_count"] == 1
    assert summary["warnings"]["low_issue_area_merits_pair_coverage"]


def test_render_markdown_includes_warnings():
    module = load_script_module()
    summary = {
        "overall": {
            "case_count": 1,
            "matched_case_count": 1,
            "matched_rate": 1.0,
            "merits_pair_count": 0,
            "merits_pair_rate": 0.0,
            "any_merits_count": 1,
            "any_merits_rate": 1.0,
            "amicus_count": 0,
            "amicus_rate": 0.0,
            "text_char_count": 10,
        },
        "by_term": [
            {
                "group": "2024",
                "case_count": 1,
                "matched_case_count": 1,
                "matched_rate": 1.0,
                "merits_pair_count": 0,
                "merits_pair_rate": 0.0,
            }
        ],
        "by_issue_area": [],
        "by_justice": [],
        "side_balance": {
            "petitioner_merits_count": 1,
            "respondent_merits_count": 0,
            "petitioner_without_respondent_count": 1,
            "respondent_without_petitioner_count": 0,
        },
        "warnings": {
            "low_term_merits_pair_coverage": [{"group": "2024", "merits_pair_rate": 0.0}],
            "low_issue_area_merits_pair_coverage": [],
            "low_justice_merits_pair_coverage": [],
        },
    }

    markdown = module.render_markdown(summary)

    assert "Rolling Benchmark Text Coverage Skew Audit" in markdown
    assert "low_term_merits_pair_coverage" in markdown
