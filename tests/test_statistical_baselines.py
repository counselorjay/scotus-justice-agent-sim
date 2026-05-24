from __future__ import annotations

from scotus_sim.statistical_baselines import (
    behavioral_probability,
    case_characterization_feature_values,
    training_rows_before,
)


def test_training_rows_before_uses_temporal_cutoff():
    cases = [
        {"case_id": "old", "decision_date": "2024-01-01"},
        {"case_id": "same_day", "decision_date": "2025-01-01"},
        {"case_id": "future", "decision_date": "2025-01-02"},
    ]
    target = {"case_id": "target", "decision_date": "2025-01-01"}

    assert [row["case_id"] for row in training_rows_before(cases, target)] == ["old"]


def test_behavioral_probability_uses_justice_issue_interactions():
    training_cases = [
        {
            "case_id": "a",
            "decision_date": "2024-01-01",
            "issue_tags": ["criminal law"],
            "actual_votes": {"justice_a": "first_party"},
        },
        {
            "case_id": "b",
            "decision_date": "2024-02-01",
            "issue_tags": ["criminal law"],
            "actual_votes": {"justice_a": "first_party"},
        },
        {
            "case_id": "c",
            "decision_date": "2024-03-01",
            "issue_tags": ["criminal law"],
            "actual_votes": {"justice_a": "second_party"},
        },
    ]
    target_case = {
        "case_id": "target",
        "decision_date": "2025-01-01",
        "issue_tags": ["criminal law"],
        "lower_court_history": "",
    }

    probability, estimates = behavioral_probability(target_case, "justice_a", training_cases)

    assert probability > 0.5
    assert any(item.name == "justice_issue" for item in estimates)


def test_case_characterization_features_ignore_unclear_and_free_text_axes():
    case = {
        "case_features": {
            "primary_doctrine": "free speech",
            "procedural_posture": "jurisdiction",
            "government_side": "second_party",
            "case_flags": ["first_amendment", "unclear"],
            "textual_axis": "unclear",
        }
    }

    assert case_characterization_feature_values(case) == [
        "case_flags=first_amendment",
        "government_side=second_party",
        "procedural_posture=jurisdiction",
    ]


def test_case_characterization_features_can_be_restricted_by_family():
    case = {
        "case_features": {
            "case_flags": ["first_amendment"],
            "government_side": "second_party",
            "procedural_posture": "jurisdiction",
        }
    }

    assert case_characterization_feature_values(case, include_keys={"government_side"}) == [
        "government_side=second_party"
    ]
