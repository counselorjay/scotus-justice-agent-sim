from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_rolling_benchmark.py"
    spec = importlib.util.spec_from_file_location("build_rolling_benchmark", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def case(case_id: str, date: str, vote: str = "first_party") -> dict:
    return {
        "case_id": case_id,
        "case_name": case_id,
        "decision_date": date,
        "actual_outcome": vote,
        "actual_votes": {"john_roberts": vote, "elena_kagan": vote},
    }


def test_build_folds_uses_only_prior_years_for_training():
    module = load_script_module()
    cases = [
        case("a", "2020-01-01"),
        case("b", "2021-01-01"),
        case("c", "2022-01-01", "second_party"),
    ]

    folds = module.build_folds(cases, min_train_years=1)

    assert [fold["test_year"] for fold in folds] == ["2021", "2022"]
    assert folds[0]["train_case_ids"] == ["a"]
    assert folds[0]["test_case_ids"] == ["b"]
    assert folds[1]["train_case_ids"] == ["a", "b"]
    assert folds[1]["test_case_ids"] == ["c"]


def test_manifest_reports_year_counts_and_notes():
    module = load_script_module()

    manifest = module.manifest_for_cases([case("a", "2020-01-01"), case("b", "2021-01-01")], min_train_years=1)

    assert manifest["benchmark_id"] == "rolling_benchmark_v1"
    assert manifest["year_counts"] == {"2020": 1, "2021": 1}
    assert manifest["fold_count"] == 1
    assert "strictly before" in " ".join(manifest["notes"])
