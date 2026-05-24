from __future__ import annotations

import importlib.util
from pathlib import Path


def load_builder_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_fresh_merits_holdout.py"
    spec = importlib.util.spec_from_file_location("build_fresh_merits_holdout", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_select_balanced_cases_prefers_vote_balance():
    builder = load_builder_module()
    candidates = [
        {"case_id": "first_9_0", "actual_votes": {str(i): "first_party" for i in range(9)}},
        {"case_id": "second_9_0", "actual_votes": {str(i): "second_party" for i in range(9)}},
        {
            "case_id": "first_5_4",
            "actual_votes": {
                **{f"f{i}": "first_party" for i in range(5)},
                **{f"s{i}": "second_party" for i in range(4)},
            },
        },
    ]

    selected = builder.select_balanced_cases(candidates, 2)

    first_votes = sum(builder.vote_counts(case)[0] for case in selected)
    second_votes = sum(builder.vote_counts(case)[1] for case in selected)
    assert abs(first_votes - second_votes) <= 1


def test_issue_tags_uses_custom_holdout_tag():
    builder = load_builder_module()

    tags = builder.issue_tags({"question": "First Amendment speech"}, {}, holdout_tag="unseen-v8")

    assert "unseen-v8" in tags
    assert "unseen-v5" not in tags
