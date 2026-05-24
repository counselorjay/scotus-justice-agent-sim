from scripts.run_issue_regime_oral_gate import issue_keys, risky_issue


def test_issue_keys_normalize_tags():
    row = {"issue_tags": [" SCDB_ISSUE_AREA=8 ", "", None]}

    assert issue_keys(row) == ["scdb_issue_area=8", "none"]


def test_risky_issue_detects_recent_harm():
    row = {"issue_tags": ["scdb_issue_area=8", "scdb_issue=80070"]}
    stats = {
        "scdb_issue_area=8": {"benefit": 1, "harm": 4, "support": 5},
        "scdb_issue=80070": {"benefit": 0, "harm": 1, "support": 1},
    }

    blocked = risky_issue(row, stats, min_support=4, min_net_harm=2, min_harm_rate=0.6)

    assert blocked["issue"] == "scdb_issue_area=8"


def test_risky_issue_ignores_low_support():
    row = {"issue_tags": ["scdb_issue_area=8"]}
    stats = {"scdb_issue_area=8": {"benefit": 0, "harm": 2, "support": 2}}

    assert risky_issue(row, stats, min_support=4, min_net_harm=2, min_harm_rate=0.6) is None
