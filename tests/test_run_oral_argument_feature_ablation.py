from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_oral_argument_feature_ablation.py"
    spec = importlib.util.spec_from_file_location("run_oral_argument_feature_ablation", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_feature_family_classifies_question_and_turn_features():
    module = load_script_module()

    assert module.feature_family("oral_argument_john_roberts_question_bucket") == "justice_questions"
    assert module.feature_family("oral_argument_john_roberts_turn_bucket") == "justice_turns"
    assert module.feature_family("oral_argument_skepticism_term_bucket") == "skepticism"
    assert module.feature_family("unrelated") is None


def test_filter_features_keeps_only_requested_families():
    module = load_script_module()
    row = {
        "features": {
            "oral_argument_available": "true",
            "oral_argument_john_roberts_question_bucket": "low",
            "oral_argument_skepticism_term_bucket": "medium",
        }
    }

    filtered = module.filter_features(row, {"availability_volume", "skepticism"})

    assert filtered["features"] == {
        "oral_argument_available": "true",
        "oral_argument_skepticism_term_bucket": "medium",
    }
