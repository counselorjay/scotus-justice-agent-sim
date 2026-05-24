from scripts.build_llm_oral_argument_features import (
    append_jsonl,
    existing_case_ids,
    features_from_extraction,
    normalize_extraction,
    select_transcripts,
    side_balanced_text,
)


def test_normalize_extraction_replaces_bad_labels():
    normalized, errors = normalize_extraction(
        {
            "petitioner_skepticism": "extreme",
            "respondent_skepticism": "high",
            "confidence": "certain",
        }
    )

    assert normalized["petitioner_skepticism"] == "unclear"
    assert normalized["respondent_skepticism"] == "high"
    assert normalized["confidence"] == "low"
    assert errors


def test_features_from_extraction_skips_evidence():
    features = features_from_extraction({"petitioner_skepticism": "medium", "evidence": ["x"]})

    assert features == {"llm_oral_petitioner_skepticism": "medium"}


def test_select_transcripts_deduplicates_cases(tmp_path):
    text_path = tmp_path / "t.txt"
    text_path.write_text("text", encoding="utf-8")
    rows = [
        {"case_id": "a", "extract_status": "ok", "text_path": str(text_path)},
        {"case_id": "a", "extract_status": "ok", "text_path": str(text_path)},
        {"case_id": "b", "extract_status": "failed", "text_path": str(text_path)},
    ]

    selected = select_transcripts(rows, None, 10)

    assert [row["case_id"] for row in selected] == ["a"]


def test_side_balanced_text_keeps_petitioner_and_respondent_windows():
    text = (
        "ORAL ARGUMENT OF A ON BEHALF OF THE PETITIONER\n"
        + "MR. A: "
        + "petitioner " * 500
        + " CHIEF JUSTICE ROBERTS: ? "
        + "ORAL ARGUMENT OF B ON BEHALF OF THE RESPONDENT\n"
        + "MR. B: "
        + "respondent " * 500
        + " CHIEF JUSTICE ROBERTS: ? "
    )

    excerpt = side_balanced_text(text, limit=1000)

    assert "[PETITIONER-SIDE ARGUMENT WINDOW]" in excerpt
    assert "[RESPONDENT-SIDE ARGUMENT WINDOW]" in excerpt
    assert "petitioner" in excerpt
    assert "respondent" in excerpt


def test_append_jsonl_and_existing_case_ids(tmp_path):
    path = tmp_path / "rows.jsonl"

    append_jsonl(path, {"case_id": "a", "value": 1})
    append_jsonl(path, {"case_id": "b", "value": 2})

    assert existing_case_ids(path) == {"a", "b"}
