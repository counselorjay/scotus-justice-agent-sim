from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_oral_argument_features.py"
    spec = importlib.util.spec_from_file_location("build_oral_argument_features", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_build_features_counts_justice_questions(tmp_path):
    module = load_script_module()
    text_path = tmp_path / "argument.txt"
    text_path.write_text(
        "CHIEF JUSTICE ROBERTS: Why is that your limiting principle? "
        "JUSTICE KAGAN: But doesn't that create a problem? "
        "MR. SMITH: No, Your Honor.",
        encoding="utf-8",
    )
    rows = [
        {
            "argument_date": "2025-04-23",
            "case_id": "case_1",
            "case_name": "Sample v. Test",
            "decision_date": "2025-06-01",
            "docket_number": "24-7",
            "text_path": str(text_path),
        }
    ]

    features = module.build_features(rows)[0]["features"]

    assert features["oral_argument_available"] == "true"
    assert features["oral_argument_john_roberts_question_bucket"] == "low"
    assert features["oral_argument_elena_kagan_question_bucket"] == "low"
    assert features["oral_argument_total_question_bucket"] == "low"
    assert features["oral_argument_liberal_question_count_bucket"] == "low"
    assert features["oral_argument_conservative_question_count_bucket"] == "low"


def test_build_features_excludes_post_decision_argument(tmp_path):
    module = load_script_module()
    text_path = tmp_path / "argument.txt"
    text_path.write_text("JUSTICE KAGAN: Why?", encoding="utf-8")
    rows = [
        {
            "argument_date": "2025-07-01",
            "case_id": "case_1",
            "decision_date": "2025-06-01",
            "text_path": str(text_path),
        }
    ]

    assert module.build_features(rows) == []


def test_build_features_adds_side_direction_buckets(tmp_path):
    module = load_script_module()
    text_path = tmp_path / "argument.txt"
    text_path.write_text(
        "ORAL ARGUMENT OF JANE DOE ON BEHALF OF THE PETITIONER "
        "JUSTICE KAGAN: Why is that right? "
        "CHIEF JUSTICE ROBERTS: But how do you limit that? "
        "ORAL ARGUMENT OF JOHN ROE ON BEHALF OF THE RESPONDENT "
        "JUSTICE KAGAN: Why shouldn't we reject that? ",
        encoding="utf-8",
    )
    rows = [
        {
            "argument_date": "2025-04-23",
            "case_id": "case_1",
            "case_name": "Sample v. Test",
            "decision_date": "2025-06-01",
            "docket_number": "24-7",
            "text_path": str(text_path),
        }
    ]

    features = module.build_features(rows)[0]["features"]

    assert features["oral_argument_advocate_side_sections_bucket"] == "medium"
    assert features["oral_argument_petitioner_pressure_bucket"] == "low"
    assert features["oral_argument_respondent_pressure_bucket"] == "low"
    assert features["oral_argument_john_roberts_petitioner_pressure_bucket"] == "low"
    assert features["oral_argument_elena_kagan_respondent_pressure_bucket"] == "low"
