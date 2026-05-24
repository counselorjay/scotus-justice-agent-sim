from __future__ import annotations

from argparse import Namespace

from scotus_sim.evaluation import case_prompt, prompt_modules_for_case, select_case_rows_with_prompt_modules
from scotus_sim.prompt_modules import available_prompt_modules, render_prompt_modules


def base_case() -> dict:
    return {
        "case_id": "example",
        "case_name": "Example",
        "facts": "Facts",
        "question": "Question",
        "legal_text": "Text",
        "precedents": "Precedent",
        "lower_court_history": "History",
        "issue_tags": [],
    }


def test_available_prompt_modules_lists_case_characterization():
    modules = available_prompt_modules()

    assert "case_characterization" in modules
    assert "side_mapping" in modules


def test_case_prompt_includes_case_characterization_module():
    case = base_case()
    case["case_characterization"] = {
        "primary_doctrine": "Article III standing",
        "procedural_posture": "Appeal from dismissal for lack of standing",
        "decision_axis": "Candidate injury versus generalized grievance",
        "relevant_frameworks": ["Lujan", "TransUnion"],
        "likely_traps": ["Do not treat merits disagreement as injury in fact."],
    }

    prompt = case_prompt(case, prompt_modules=["case_characterization"])

    assert "Case characterization module:" in prompt
    assert "Primary doctrine: Article III standing" in prompt
    assert "Likely traps:" in prompt


def test_case_prompt_includes_side_mapping_module():
    case = base_case()
    case["side_labels"] = {
        "first_party": "Vote for petitioner.",
        "second_party": "Vote for respondent.",
    }

    prompt = case_prompt(case, prompt_modules=["side_mapping"])

    assert "Side-mapping module:" in prompt
    assert "first_party: Vote for petitioner." in prompt
    assert "second_party: Vote for respondent." in prompt


def test_render_prompt_modules_rejects_unknown_module():
    try:
        render_prompt_modules(base_case(), ["missing_module"])
    except ValueError as exc:
        assert "Unknown prompt module" in str(exc)
        assert "case_characterization" in str(exc)
    else:
        raise AssertionError("Expected unknown prompt module to raise ValueError")


def test_prompt_modules_for_case_merges_case_modules_when_enabled():
    case = base_case()
    case["prompt_modules"] = ["case_characterization", "side_mapping"]
    args = Namespace(prompt_module=["case_guidance"], enable_case_prompt_modules=True)

    modules = prompt_modules_for_case(case, args)

    assert modules == ["case_guidance", "case_characterization", "side_mapping"]


def test_prompt_modules_for_case_applies_justice_specific_exclusions():
    case = base_case()
    case["prompt_modules"] = ["case_characterization", "side_mapping"]
    case["prompt_module_exclusions"] = {
        "clarence_thomas": ["case_characterization"],
    }
    args = Namespace(prompt_module=[], enable_case_prompt_modules=True)

    modules = prompt_modules_for_case(case, args, "clarence_thomas")

    assert modules == ["side_mapping"]


def test_prompt_modules_for_case_ignores_case_modules_by_default():
    case = base_case()
    case["prompt_modules"] = ["case_characterization"]
    args = Namespace(prompt_module=[], enable_case_prompt_modules=False)

    assert prompt_modules_for_case(case, args) == []


def test_select_case_rows_with_prompt_modules():
    cases = [
        {"case_id": "a", "prompt_modules": ["case_characterization"]},
        {"case_id": "b", "prompt_modules": []},
        {"case_id": "c"},
        {"case_id": "d", "prompt_modules": ["side_mapping"]},
    ]

    selected = select_case_rows_with_prompt_modules(cases)

    assert [case["case_id"] for case in selected] == ["a", "d"]
