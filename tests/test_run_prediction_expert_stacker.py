from __future__ import annotations

import importlib.util
import json
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_prediction_expert_stacker.py"
    spec = importlib.util.spec_from_file_location("run_prediction_expert_stacker", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_row_probability_falls_back_to_vote_when_probability_missing():
    module = load_script_module()

    assert module.row_probability({"predicted_vote": "first_party"}) == 1.0
    assert module.row_probability({"predicted_vote": "second_party"}) == 0.0
    assert module.row_probability({"probability_first_party": "0.25", "predicted_vote": "first_party"}) == 0.25


def test_train_logistic_learns_simple_signal():
    module = load_script_module()
    examples = [
        ([1.0, -2.0], 0, {}),
        ([1.0, -1.0], 0, {}),
        ([1.0, 1.0], 1, {}),
        ([1.0, 2.0], 1, {}),
    ]

    weights = module.train_logistic(examples, epochs=200, learning_rate=0.05, l2=0.01)

    assert module.predict_probability([1.0, 2.0], weights) > 0.5
    assert module.predict_probability([1.0, -2.0], weights) < 0.5


def write_predictions(path: Path, votes: list[tuple[float, str]]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for index, (probability, actual) in enumerate(votes):
            predicted = "first_party" if probability >= 0.5 else "second_party"
            row = {
                "actual_vote": actual,
                "case_id": f"case_{index}",
                "cohort": "fixture",
                "confidence": max(probability, 1 - probability),
                "correct": predicted == actual,
                "issue_tags": ["fixture"],
                "justice_slug": "john_roberts",
                "model": "fixture",
                "predicted_vote": predicted,
                "probability_first_party": probability,
            }
            handle.write(json.dumps(row) + "\n")


def test_cross_validate_stack_blocks_when_margin_fails(tmp_path, monkeypatch):
    module = load_script_module()
    for split in ["v6", "v7", "v8"]:
        write_predictions(
            tmp_path / f"null_{split}.jsonl",
            [(1.0, "first_party"), (1.0, "first_party"), (1.0, "second_party"), (1.0, "second_party")],
        )
        write_predictions(
            tmp_path / f"expert_{split}.jsonl",
            [(0.6, "first_party"), (0.6, "first_party"), (0.4, "second_party"), (0.4, "second_party")],
        )
    candidates = {
        "always_first": str(tmp_path / "null_{split}.jsonl"),
        "expert": str(tmp_path / "expert_{split}.jsonl"),
    }

    eligible, reports = module.cross_validate_stack(
        candidates,
        validation_splits=["v6", "v7"],
        expert_names=["expert"],
        null_candidate="always_first",
        min_margin_each_split=3,
        epochs=80,
        learning_rate=0.05,
        l2=0.01,
    )

    assert eligible is False
    assert len(reports) == 2
