from __future__ import annotations

import importlib.util
import json
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "run_prediction_expert_selector.py"
    spec = importlib.util.spec_from_file_location("run_prediction_expert_selector", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def write_predictions(path: Path, correct: int, total: int = 4) -> None:
    rows = []
    for index in range(total):
        actual = "first_party"
        predicted = "first_party" if index < correct else "second_party"
        rows.append(
            {
                "actual_vote": actual,
                "case_id": f"case_{index}",
                "confidence": 1.0,
                "cohort": "fixture",
                "correct": predicted == actual,
                "issue_tags": ["fixture"],
                "justice_slug": "john_roberts",
                "model": "fixture",
                "predicted_vote": predicted,
            }
        )
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")


def test_choose_candidate_requires_margin_on_each_validation_split(tmp_path):
    module = load_script_module()
    for split, null_correct, good_correct, brittle_correct in [
        ("v6", 2, 3, 4),
        ("v7", 2, 3, 1),
        ("v8", 2, 3, 4),
    ]:
        write_predictions(tmp_path / f"null_{split}.jsonl", null_correct)
        write_predictions(tmp_path / f"good_{split}.jsonl", good_correct)
        write_predictions(tmp_path / f"brittle_{split}.jsonl", brittle_correct)

    selected, manifest = module.choose_candidate(
        {
            "always_first": str(tmp_path / "null_{split}.jsonl"),
            "good": str(tmp_path / "good_{split}.jsonl"),
            "brittle": str(tmp_path / "brittle_{split}.jsonl"),
        },
        target_split="v8",
        validation_splits=["v6", "v7"],
        null_candidate="always_first",
        min_margin_each_split=1,
    )

    assert selected == "good"
    assert manifest["selected_candidate"] == "good"
    brittle = [row for row in manifest["candidate_scores"] if row["candidate"] == "brittle"][0]
    assert brittle["eligible"] is False


def test_choose_candidate_falls_back_when_no_candidate_beats_null(tmp_path):
    module = load_script_module()
    for split in ["v6", "v7", "v8"]:
        write_predictions(tmp_path / f"null_{split}.jsonl", 3)
        write_predictions(tmp_path / f"weak_{split}.jsonl", 3)

    selected, _manifest = module.choose_candidate(
        {
            "always_first": str(tmp_path / "null_{split}.jsonl"),
            "weak": str(tmp_path / "weak_{split}.jsonl"),
        },
        target_split="v8",
        validation_splits=["v6", "v7"],
        null_candidate="always_first",
        min_margin_each_split=1,
    )

    assert selected == "always_first"
