from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_outside_box_module_sweep.py"
    spec = importlib.util.spec_from_file_location("run_outside_box_module_sweep", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_oral_proxy_features_use_docket_depth():
    module = load_script_module()
    features = module.oral_proxy_features(
        {"case_id": "c"},
        "john_roberts",
        {
            "document_count": 25,
            "role_amicus_brief": 8,
            "role_merits_brief_petitioner": 1,
            "role_merits_brief_respondent": 1,
            "text_chars": 250000,
        },
    )

    assert "oral_proxy_merits_pair=true" in features
    assert "oral_proxy_amicus_volume=medium" in features


def test_sequence_probability_picks_first_confident_module():
    module = load_script_module()
    probability, selected = module.sequence_probability(
        {
            "a": (0.55, []),
            "b": (0.35, []),
            "c": (0.9, []),
        },
        ("a", "b", "c"),
        0.6,
    )

    assert probability == 0.35
    assert selected == "b"


def test_null_failure_detector_defaults_to_first_party_when_weak():
    module = load_script_module()
    counts = {"null_failure=bias": [4.0, 6.0], "justice=j": [2.0, 3.0]}
    probability, evidence = module.module_probability(
        {"case_id": "c", "actual_votes": {}, "issue_tags": []},
        "j",
        "null_failure_detector",
        counts,
        {},
    )

    assert probability == 1.0
    assert evidence
