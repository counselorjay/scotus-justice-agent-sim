from scripts.run_transfer_aware_oral_selector import choose_candidate, era_bucket, segment_keys


def test_era_bucket_groups_years():
    assert era_bucket("rolling_year_2014") == "early"
    assert era_bucket("rolling_year_2018") == "middle"
    assert era_bucket("rolling_year_2024") == "recent"


def test_segment_keys_include_issue_margin_and_oral_features():
    baseline = {
        "case_id": "a",
        "issue_tags": ["Speech"],
        "justice_slug": "kagan",
        "probability_first_party": 0.52,
    }
    candidate = {"probability_first_party": 0.71}
    segments = segment_keys(
        "rolling_year_2024",
        baseline,
        candidate,
        {"a": {"oral_argument_available": "true"}},
    )

    assert "era=recent" in segments
    assert "issue=speech" in segments
    assert "margin_pair=low|strong" in segments
    assert "oral=oral_argument_available:true" in segments


def test_choose_candidate_uses_prior_segment_stats():
    baseline = {
        "case_id": "a",
        "issue_tags": [],
        "justice_slug": "kagan",
        "predicted_vote": "first_party",
        "probability_first_party": 0.52,
    }
    candidate = {"predicted_vote": "second_party", "probability_first_party": 0.71}
    selected = choose_candidate(
        "rolling_year_2024",
        baseline,
        {"questions_only": candidate},
        ["no_oral", "questions_only"],
        {("questions_only", "margin_pair=low|strong"): {"benefit": 4, "harm": 1, "support": 5}},
        {},
        min_support=5,
        min_net_gain=1,
        min_precision=0.55,
    )

    assert selected["candidate"] == "questions_only"
