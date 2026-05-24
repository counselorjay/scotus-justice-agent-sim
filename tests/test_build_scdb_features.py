from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_scdb_features.py"
    spec = importlib.util.spec_from_file_location("build_scdb_features", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_normalize_docket_removes_noise():
    module = load_script_module()

    assert module.normalize_docket(" No. 22-193 ") == "22-193"
    assert module.normalize_docket("23-191 ") == "23-191"


def test_features_exclude_post_decision_fields_by_default():
    module = load_script_module()
    row = {
        "caseDisposition": "2",
        "caseSource": "29",
        "certReason": "12",
        "decisionDirection": "1",
        "issue": "20180",
        "issueArea": "2",
        "petitioner": "198",
        "term": "2024",
    }

    features = module.features_from_scdb(row, include_issue_fields=False)

    assert features["scdb_caseSource"] == "29"
    assert features["scdb_certReason"] == "12"
    assert features["scdb_petitioner"] == "198"
    assert features["scdb_term"] == "2024"
    assert "scdb_caseDisposition" not in features
    assert "scdb_decisionDirection" not in features
    assert "scdb_issue" not in features


def test_issue_fields_are_opt_in():
    module = load_script_module()

    features = module.features_from_scdb({"issue": "20180", "issueArea": "2"}, include_issue_fields=True)

    assert features["scdb_issue"] == "20180"
    assert features["scdb_issueArea"] == "2"
