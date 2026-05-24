from scripts.run_oral_family_selector import BASELINE, choose_candidate, segment_keys


def test_segment_keys_include_oral_feature_segments():
    row = {
        "case_id": "case-1",
        "cohort": "current",
        "issue_tags": ["speech"],
        "justice_slug": "kagan",
    }
    feature_map = {"case-1": {"oral_argument_available": True}}

    keys = segment_keys(row, feature_map)

    assert "global" in keys
    assert "justice=kagan" in keys
    assert "issue=speech" in keys
    assert "oral=oral_argument_available:true" in keys


def test_choose_candidate_prefers_best_prior_segment():
    baseline = {"case_id": "case-1", "justice_slug": "kagan", "predicted_vote": "affirm"}
    candidates = {
        "raw_oral_v1": {"predicted_vote": "reverse"},
        "questions_only": {"predicted_vote": "reverse"},
    }
    stats = {
        ("raw_oral_v1", "global"): {"benefit": 3, "harm": 1, "support": 4},
        ("questions_only", "global"): {"benefit": 5, "harm": 1, "support": 6},
    }

    selected = choose_candidate(
        baseline,
        candidates,
        [BASELINE, "raw_oral_v1", "questions_only"],
        stats,
        {},
        min_support=4,
        min_net_gain=1,
        min_precision=0.5,
    )

    assert selected["candidate"] == "questions_only"


def test_choose_candidate_falls_back_when_guard_not_met():
    baseline = {"case_id": "case-1", "justice_slug": "kagan", "predicted_vote": "affirm"}
    candidates = {"raw_oral_v1": {"predicted_vote": "reverse"}}
    stats = {("raw_oral_v1", "global"): {"benefit": 2, "harm": 2, "support": 4}}

    selected = choose_candidate(
        baseline,
        candidates,
        [BASELINE, "raw_oral_v1"],
        stats,
        {},
        min_support=4,
        min_net_gain=1,
        min_precision=0.5,
    )

    assert selected is None
