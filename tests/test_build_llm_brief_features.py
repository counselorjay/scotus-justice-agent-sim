from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_llm_brief_features.py"
    spec = importlib.util.spec_from_file_location("build_llm_brief_features", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_normalize_extraction_clamps_unknown_labels_and_evidence():
    module = load_script_module()

    normalized = module.normalize_extraction(
        {
            "lower_court_winner": "First Party",
            "supreme_court_requested_action": "overrule everything",
            "primary_legal_domain": "Tribal",
            "decision_axis": "Statutory",
            "petitioner_argument_theme": "Textual Plain Meaning",
            "respondent_argument_theme": "Government Authority",
            "amicus_support_direction": "Petitioner",
            "sg_participation": "Amicus Respondent",
            "confidence": "HIGH",
            "evidence": ["useful", "", "x" * 400, "extra"],
        }
    )

    assert normalized["lower_court_winner"] == "first_party"
    assert normalized["supreme_court_requested_action"] == "unclear"
    assert normalized["primary_legal_domain"] == "tribal"
    assert normalized["decision_axis"] == "statutory"
    assert normalized["petitioner_argument_theme"] == "textual_plain_meaning"
    assert normalized["respondent_argument_theme"] == "government_authority"
    assert normalized["amicus_support_direction"] == "petitioner"
    assert normalized["sg_participation"] == "amicus_respondent"
    assert normalized["confidence"] == "high"
    assert len(normalized["evidence"]) == 3
    assert len(normalized["evidence"][1]) == 240
