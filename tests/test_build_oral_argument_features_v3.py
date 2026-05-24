from scripts.build_oral_argument_features_v3 import (
    argument_sections,
    density_bucket,
    normalize_side_text,
    section_metrics,
)


def test_normalize_side_text_handles_amicus_support():
    assert normalize_side_text("United States, as amicus curiae, supporting the Petitioners") == "petitioner"
    assert normalize_side_text("United States, as amicus curiae, supporting Respondents") == "respondent"


def test_argument_sections_extract_sides():
    text = (
        "ORAL ARGUMENT OF JANE DOE ON BEHALF OF THE PETITIONERS "
        "MS. DOE: Opening. JUSTICE KAGAN: Why? "
        "ORAL ARGUMENT OF JOHN ROE ON BEHALF OF THE RESPONDENT "
        "MR. ROE: Answer. JUSTICE ALITO: But how?"
    )

    sections = argument_sections(text)

    assert [section["side"] for section in sections] == ["petitioner", "respondent"]


def test_section_metrics_counts_side_skepticism():
    text = (
        "ORAL ARGUMENT OF JANE DOE ON BEHALF OF THE PETITIONERS "
        "MS. DOE: Opening words. JUSTICE KAGAN: Why is that a problem? "
        "ORAL ARGUMENT OF JOHN ROE ON BEHALF OF THE RESPONDENT "
        "MR. ROE: Answer words. JUSTICE ALITO: But how?"
    )

    metrics = section_metrics(text)

    assert metrics["justice_questions_by_side"]["petitioner"]["elena_kagan"] == 1
    assert metrics["justice_skepticism_by_side"]["petitioner"]["elena_kagan"] >= 2
    assert metrics["justice_questions_by_side"]["respondent"]["samuel_alito"] == 1


def test_density_bucket():
    assert density_bucket(0, 0) == "none"
    assert density_bucket(1, 2000) == "low"
    assert density_bucket(6, 2000) == "medium"
    assert density_bucket(10, 1000) == "high"
