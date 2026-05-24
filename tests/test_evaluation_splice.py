from __future__ import annotations

import pytest

from scotus_sim.evaluation import apply_prediction_policy, select_case_rows, splice_prediction_runs


def test_splice_prediction_runs_replaces_matching_rows_only():
    baseline = [
        {"case_id": "case_a", "justice_slug": "justice_1", "predicted_vote": "old"},
        {"case_id": "case_b", "justice_slug": "justice_1", "predicted_vote": "keep"},
    ]
    replacement = [
        {"case_id": "case_a", "justice_slug": "justice_1", "predicted_vote": "new"},
        {"case_id": "case_c", "justice_slug": "justice_1", "predicted_vote": "ignore"},
    ]

    spliced = splice_prediction_runs(baseline, replacement)

    assert spliced == [
        {
            "case_id": "case_a",
            "justice_slug": "justice_1",
            "predicted_vote": "new",
            "splice_source": "replacement",
        },
        {
            "case_id": "case_b",
            "justice_slug": "justice_1",
            "predicted_vote": "keep",
            "splice_source": "baseline",
        },
    ]


def test_splice_prediction_runs_can_limit_replacement_case_ids():
    baseline = [
        {"case_id": "case_a", "justice_slug": "justice_1", "predicted_vote": "old_a"},
        {"case_id": "case_b", "justice_slug": "justice_1", "predicted_vote": "old_b"},
    ]
    replacement = [
        {"case_id": "case_a", "justice_slug": "justice_1", "predicted_vote": "new_a"},
        {"case_id": "case_b", "justice_slug": "justice_1", "predicted_vote": "new_b"},
    ]

    spliced = splice_prediction_runs(baseline, replacement, {"case_b"})

    assert [row["predicted_vote"] for row in spliced] == ["old_a", "new_b"]
    assert [row["splice_source"] for row in spliced] == ["baseline", "replacement"]


def test_splice_prediction_runs_can_limit_replacement_justice_slugs():
    baseline = [
        {"case_id": "case_a", "justice_slug": "justice_1", "predicted_vote": "old_1"},
        {"case_id": "case_a", "justice_slug": "justice_2", "predicted_vote": "old_2"},
    ]
    replacement = [
        {"case_id": "case_a", "justice_slug": "justice_1", "predicted_vote": "new_1"},
        {"case_id": "case_a", "justice_slug": "justice_2", "predicted_vote": "new_2"},
    ]

    spliced = splice_prediction_runs(baseline, replacement, {"case_a"}, {"justice_2"})

    assert [row["predicted_vote"] for row in spliced] == ["old_1", "new_2"]
    assert [row["splice_source"] for row in spliced] == ["baseline", "replacement"]


def test_splice_prediction_runs_preserves_existing_splice_source():
    baseline = [
        {
            "case_id": "case_a",
            "justice_slug": "justice_1",
            "predicted_vote": "old_a",
            "splice_source": "first_intervention",
        },
        {"case_id": "case_b", "justice_slug": "justice_1", "predicted_vote": "old_b"},
    ]
    replacement = [{"case_id": "case_b", "justice_slug": "justice_1", "predicted_vote": "new_b"}]

    spliced = splice_prediction_runs(baseline, replacement, source_label="second_intervention")

    assert [row["splice_source"] for row in spliced] == ["first_intervention", "second_intervention"]


def test_apply_prediction_policy_applies_interventions_in_order(tmp_path):
    first = tmp_path / "first.jsonl"
    second = tmp_path / "second.jsonl"
    first.write_text(
        '{"case_id":"case_a","justice_slug":"justice_1","predicted_vote":"first"}\n'
        '{"case_id":"case_b","justice_slug":"justice_1","predicted_vote":"ignored"}\n',
        encoding="utf-8",
    )
    second.write_text(
        '{"case_id":"case_a","justice_slug":"justice_1","predicted_vote":"second"}\n',
        encoding="utf-8",
    )
    policy = {
        "interventions": [
            {"name": "first", "replacement": str(first), "case_ids": ["case_a"]},
            {
                "name": "second",
                "replacement": str(second),
                "case_ids": ["case_a"],
                "justice_slugs": ["justice_1"],
            },
        ]
    }

    rows, applied = apply_prediction_policy(
        [{"case_id": "case_a", "justice_slug": "justice_1", "predicted_vote": "baseline"}],
        policy,
        tmp_path / "policy.json",
    )

    assert rows[0]["predicted_vote"] == "second"
    assert rows[0]["splice_source"] == "second"
    assert [entry["replaced_rows"] for entry in applied] == [1, 1]
    assert applied[1]["justice_slugs"] == ["justice_1"]


def test_select_case_rows_returns_requested_cases_in_source_order():
    cases = [
        {"case_id": "case_a"},
        {"case_id": "case_b"},
        {"case_id": "case_c"},
    ]

    assert select_case_rows(cases, {"case_c", "case_a"}) == [
        {"case_id": "case_a"},
        {"case_id": "case_c"},
    ]


def test_select_case_rows_rejects_missing_case_ids():
    with pytest.raises(ValueError, match="missing_case"):
        select_case_rows([{"case_id": "case_a"}], {"missing_case"})
