from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_latest_accuracy_methods_v1.py"
    spec = importlib.util.spec_from_file_location("run_latest_accuracy_methods_v1", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_candidate_path_maps_prediction_families():
    module = load_script_module()
    root = Path("out")

    assert module.candidate_path(root, "rolling_year_2024", "structured_lower_only") == (
        root / "structured_sweep" / "predictions" / "rolling_year_2024_lower_only.jsonl"
    )
    assert module.candidate_path(root, "rolling_year_2024", "calibrated_pockets") == (
        root / "calibrated_pockets" / "predictions" / "rolling_year_2024_calibrated_pockets.jsonl"
    )
    assert module.candidate_path(root, "rolling_year_2024", "justice_prior") == (
        root / "baselines" / "predictions" / "rolling_year_2024_justice_prior.jsonl"
    )


def test_portfolio_vote_defaults_to_first_party_on_tie():
    module = load_script_module()
    key = ("case", "justice")
    row_maps = {
        "a": {key: {"predicted_vote": "first_party"}},
        "b": {key: {"predicted_vote": "second_party"}},
    }

    vote, meta = module.method_portfolio_vote(row_maps, key, ["a", "b"])

    assert vote == "first_party"
    assert meta["vote_counts"] == {"first_party": 1, "second_party": 1}


def test_local_selector_requires_prior_net_gain():
    module = load_script_module()
    key = ("case", "justice")
    null_row = {
        "actual_vote": "second_party",
        "cohort": "mature",
        "issue_tags": ["x"],
        "justice_slug": "j",
        "predicted_vote": "first_party",
    }
    row_maps = {"candidate": {key: {"predicted_vote": "second_party"}}}
    segment_history = {
        "justice=j": {
            "candidate": {"benefit": 6, "harm": 1, "support": 7},
        }
    }

    vote, meta = module.method_local_selector(
        null_row,
        row_maps,
        key,
        segment_history,
        min_support=5,
        min_net_gain=3,
    )

    assert vote == "second_party"
    assert meta["selected"]["candidate"] == "candidate"


def test_clone_with_vote_marks_correctness_and_metadata():
    module = load_script_module()
    row = module.clone_with_vote(
        {"actual_vote": "second_party", "predicted_vote": "first_party"},
        "second_party",
        "model",
        {"x": 1},
    )

    assert row["correct"] is True
    assert row["model"] == "model"
    assert row["latest_accuracy_method"] == {"x": 1}
