from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_guarded_oral_argument_selector.py"
    spec = importlib.util.spec_from_file_location("run_guarded_oral_argument_selector", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_choose_oral_requires_prior_segment_gain():
    module = load_script_module()
    baseline = {
        "case_id": "case_1",
        "cohort": "current",
        "issue_tags": ["speech"],
        "justice_slug": "john_roberts",
        "predicted_vote": "first_party",
    }
    oral = {"predicted_vote": "second_party"}
    feature_map = {"case_1": {"oral_argument_available": "true"}}
    stats = {
        "oral=oral_argument_available:true": {"benefit": 8, "harm": 2, "support": 10}
    }

    selected = module.choose_oral(
        baseline,
        oral,
        stats,
        feature_map,
        min_support=10,
        min_net_gain=4,
        min_precision=0.7,
    )

    assert selected["segment"] == "oral=oral_argument_available:true"


def test_summarize_tracks_selector_vs_oral_and_baseline():
    module = load_script_module()

    def row(case_id: str, predicted: str, actual: str = "first_party"):
        return {
            "actual_vote": actual,
            "case_id": case_id,
            "cohort": "current",
            "correct": predicted == actual,
            "issue_tags": [],
            "justice_slug": "j",
            "predicted_vote": predicted,
        }

    maps = {
        "rolling_year_2020": {
            "behavioral_no_oral": {("a", "j"): row("a", "first_party")},
            "behavioral_with_oral_v1": {("a", "j"): row("a", "second_party")},
        }
    }
    summary = module.summarize(
        [{"fold_id": "rolling_year_2020", "correct": 1, "total": 1, "switch_count": 0}],
        maps,
        ["rolling_year_2020"],
    )

    assert summary["aggregate"]["guarded_oral_argument_selector"]["delta_vs_baseline"] == 0
    assert summary["aggregate"]["guarded_oral_argument_selector"]["delta_vs_oral"] == 1
