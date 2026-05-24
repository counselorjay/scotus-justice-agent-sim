from __future__ import annotations

from scotus_sim.leakage_audit import audit_predictions, source_mentions_case


def test_source_mentions_case_requires_meaningful_overlap():
    assert source_mentions_case("Cruz v. Arizona", "Cruz v. Arizona")
    assert not source_mentions_case("Federal Election Comm'n v. Ted Cruz", "Cruz v. Arizona")
    assert not source_mentions_case("United States v. Texas", "Brown v. United States")
    assert not source_mentions_case("New York v. New Jersey", "Galette v. New Jersey Transit Corp.")
    assert source_mentions_case("New York v. New Jersey", "New York v. New Jersey")
    assert not source_mentions_case(
        "Amy Coney Barrett Supreme Court Confirmation Hearing",
        "Barrett v. United States",
    )


def test_audit_predictions_flags_tuning_and_post_decision_sources():
    cases = [
        {
            "case_id": "case_a",
            "case_name": "Alpha v. Beta",
            "decision_date": "2024-06-01",
        }
    ]
    predictions = [
        {
            "case_id": "case_a",
            "justice_slug": "justice_1",
            "decision_date": "2024-06-01",
            "actual_vote": "first_party",
            "predicted_vote": "first_party",
            "correct": True,
            "cohort": "mature",
            "issue_tags": ["test"],
            "retrieved_sources": [
                {"title": "Alpha v. Beta", "date": "2024-06-02", "url": "https://example.test/opinion"}
            ],
            "splice_source": "targeted_fix",
        }
    ]

    report = audit_predictions(predictions, cases)

    assert report["overall"]["accuracy"] == 1.0
    assert report["tuned_row_count"] == 1
    assert report["source_date_leak_count"] == 1
    assert report["same_case_source_flag_count"] == 1
    assert not report["unseen_guard_pass"]
    assert len(report["unseen_guard_failures"]) == 3
    assert report["warnings"]


def test_audit_predictions_unseen_guard_passes_clean_artifact():
    cases = [
        {
            "case_id": "case_a",
            "case_name": "Alpha v. Beta",
            "decision_date": "2024-06-01",
        }
    ]
    predictions = [
        {
            "case_id": "case_a",
            "justice_slug": "justice_1",
            "decision_date": "2024-06-01",
            "actual_vote": "first_party",
            "predicted_vote": "first_party",
            "correct": True,
            "cohort": "mature",
            "issue_tags": ["test"],
            "retrieved_sources": [
                {"title": "Gamma v. Delta", "date": "2024-05-01", "url": "https://example.test/opinion"}
            ],
        }
    ]

    report = audit_predictions(predictions, cases, prior_rows=[{"case_id": "case_b"}])

    assert report["unseen_guard_pass"]
    assert report["unseen_guard_failures"] == []
