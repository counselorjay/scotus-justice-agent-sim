from scripts.audit_llm_oral_extraction_bias import (
    balanced_window_coverage,
    prompt_ranges,
    side_prompt_coverage,
)


def test_prompt_ranges_uses_head_and_tail_for_long_text():
    assert prompt_ranges(100, 20) == [(0, 10), (90, 100)]


def test_side_prompt_coverage_exposes_middle_respondent_gap():
    text = (
        "ORAL ARGUMENT OF A ON BEHALF OF THE PETITIONER\n"
        + "MR. A: "
        + "p" * 100
        + " CHIEF JUSTICE ROBERTS: ? "
        + "ORAL ARGUMENT OF B ON BEHALF OF THE RESPONDENT\n"
        + "MR. B: "
        + "r" * 100
        + " CHIEF JUSTICE ROBERTS: ? "
        + "REBUTTAL ARGUMENT OF A ON BEHALF OF THE PETITIONER\n"
        + "MR. A: "
        + "p" * 100
    )

    coverage = side_prompt_coverage(text, max_chars=80)

    assert coverage["petitioner"]["prompt_chars"] > 0
    assert coverage["respondent"]["prompt_chars"] == 0


def test_balanced_window_coverage_allocates_to_both_sides():
    text = (
        "ORAL ARGUMENT OF A ON BEHALF OF THE PETITIONER\n"
        + "MR. A: "
        + "p" * 100
        + " CHIEF JUSTICE ROBERTS: ? "
        + "ORAL ARGUMENT OF B ON BEHALF OF THE RESPONDENT\n"
        + "MR. B: "
        + "r" * 100
        + " CHIEF JUSTICE ROBERTS: ? "
    )

    coverage = balanced_window_coverage(text, max_chars=80)

    assert coverage["petitioner"]["prompt_chars"] == 40
    assert coverage["respondent"]["prompt_chars"] == 40
