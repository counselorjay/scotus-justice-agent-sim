from __future__ import annotations

from scotus_sim.split_report import render_markdown, summarize_split


def test_summarize_split_reports_vote_skew_and_null_baselines():
    cases = [
        {
            "case_id": "a",
            "actual_outcome": "first_party",
            "actual_votes": {"j1": "first_party", "j2": "first_party"},
            "decision_date": "2025-01-01",
            "issue_tags": ["speech"],
        },
        {
            "case_id": "b",
            "actual_outcome": "second_party",
            "actual_votes": {"j1": "first_party", "j2": "second_party"},
            "decision_date": "2025-02-01",
            "issue_tags": ["speech", "procedure"],
        },
    ]

    summary = summarize_split(cases, skew_warning_threshold=0.7)

    assert summary["case_count"] == 2
    assert summary["vote_row_count"] == 4
    assert summary["null_baselines"]["always_first_party"]["correct"] == 3
    assert summary["null_baselines"]["always_first_party"]["accuracy"] == 0.75
    assert "vote_side_skew: one side exceeds 70% of justice-vote rows" in summary["warnings"]
    assert summary["issue_tag_counts"]["speech"] == 2


def test_render_markdown_includes_null_and_case_margins(tmp_path):
    summary = summarize_split(
        [
            {
                "case_id": "a",
                "actual_outcome": "first_party",
                "actual_votes": {"j1": "first_party", "j2": "second_party"},
            }
        ]
    )

    markdown = render_markdown(summary, tmp_path / "cases.jsonl")

    assert "Always-first-party null" in markdown
    assert "a: 1-1 first/second" in markdown
