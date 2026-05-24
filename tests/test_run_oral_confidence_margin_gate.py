from scripts.run_oral_confidence_margin_gate import (
    baseline_confidence_bucket,
    margin_segments,
    oral_move_bucket,
    risky_margin,
)


def test_margin_buckets():
    baseline = {"probability_first_party": 0.7}
    candidate = {"probability_first_party": 0.54}

    assert baseline_confidence_bucket(baseline) == "high"
    assert oral_move_bucket(baseline, candidate) == "strong"


def test_margin_segments_include_pair():
    baseline = {"probability_first_party": 0.56}
    candidate = {"probability_first_party": 0.59}

    segments = margin_segments(baseline, candidate)

    assert "baseline_confidence=low" in segments
    assert "oral_move=weak" in segments
    assert "margin_pair=low|weak" in segments


def test_risky_margin_detects_harmful_segment():
    baseline = {"probability_first_party": 0.7}
    candidate = {"probability_first_party": 0.54}
    stats = {
        "baseline_confidence=high": {"benefit": 1, "harm": 5, "support": 6},
        "oral_move=strong": {"benefit": 3, "harm": 3, "support": 6},
    }

    blocked = risky_margin(baseline, candidate, stats, min_support=5, min_net_harm=2, min_harm_rate=0.6)

    assert blocked["segment"] == "baseline_confidence=high"


def test_risky_margin_ignores_low_support():
    baseline = {"probability_first_party": 0.7}
    candidate = {"probability_first_party": 0.54}
    stats = {"baseline_confidence=high": {"benefit": 0, "harm": 2, "support": 2}}

    assert risky_margin(baseline, candidate, stats, min_support=5, min_net_harm=2, min_harm_rate=0.6) is None
