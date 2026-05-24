from collections import Counter

from scripts.audit_oral_argument_drift import distribution_distance, jaccard, normalized, top_distribution_gaps


def test_normalized_distribution():
    assert normalized(Counter({"a": 3, "b": 1})) == {"a": 0.75, "b": 0.25}


def test_distribution_distance():
    left = {"a": 0.75, "b": 0.25}
    right = {"a": 0.25, "c": 0.75}

    assert distribution_distance(left, right) == 0.75


def test_top_distribution_gaps():
    gaps = top_distribution_gaps({"a": 0.8, "b": 0.2}, {"a": 0.3, "c": 0.7}, 2)

    assert gaps[0]["key"] == "c"
    assert gaps[1]["key"] == "a"


def test_jaccard():
    assert jaccard({1, 2}, {2, 3}) == 1 / 3
    assert jaccard(set(), set()) == 1.0
