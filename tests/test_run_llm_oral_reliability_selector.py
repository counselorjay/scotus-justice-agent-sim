from scripts.run_llm_oral_reliability_selector import choose_candidate, llm_reliability_segments


def test_llm_reliability_segments_requires_features():
    assert llm_reliability_segments({"case_id": "missing"}, {}) == []


def test_llm_reliability_segments_includes_compact_labels():
    segments = llm_reliability_segments(
        {"case_id": "a", "justice_slug": "kagan"},
        {
            "a": {
                "llm_oral_confidence": "medium",
                "llm_oral_apparent_pressure_side": "petitioner",
                "llm_oral_petitioner_skepticism": "low",
                "llm_oral_respondent_skepticism": "high",
            }
        },
    )

    assert "llm_oral_present" in segments
    assert "llm=confidence:medium" in segments
    assert "justice_llm=kagan|apparent_pressure_side:petitioner" in segments
    assert "skeptic_pair=low|high" in segments


def test_choose_candidate_uses_prior_segment_stats():
    baseline = {"case_id": "a", "justice_slug": "kagan", "predicted_vote": "first_party"}
    candidate = {"case_id": "a", "justice_slug": "kagan", "predicted_vote": "second_party"}
    selected = choose_candidate(
        baseline,
        {"questions_only": candidate},
        ["no_oral", "questions_only"],
        {("questions_only", "llm=confidence:medium"): {"benefit": 4, "harm": 1, "support": 5}},
        {"a": {"llm_oral_confidence": "medium"}},
        min_support=5,
        min_net_gain=1,
        min_precision=0.55,
    )

    assert selected["candidate"] == "questions_only"
