from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_llm_brief_derived_features.py"
    spec = importlib.util.spec_from_file_location("build_llm_brief_derived_features", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_requested_action_target_side_uses_lower_court_winner():
    module = load_script_module()

    assert module.requested_action_target_side("second_party", "reverse") == "first_party"
    assert module.requested_action_target_side("second_party", "affirm") == "second_party"
    assert module.requested_action_target_side("first_party", "vacate") == "second_party"
    assert module.requested_action_target_side("mixed", "reverse") == "unclear"


def test_derived_features_normalize_sg_and_amicus_direction():
    module = load_script_module()
    case = {
        "case_id": "example",
        "case_name": "United States v. Smith",
        "side_labels": {"first_party": "United States", "second_party": "Smith"},
    }
    features = module.derived_features(
        case,
        {
            "llm_amicus_support_direction": "respondent",
            "llm_confidence": "high",
            "llm_decision_axis": "statutory",
            "llm_lower_court_winner": "second_party",
            "llm_petitioner_argument_theme": "textual_plain_meaning",
            "llm_primary_legal_domain": "criminal",
            "llm_respondent_argument_theme": "procedural_barrier",
            "llm_sg_participation": "petitioner_side",
            "llm_supreme_court_requested_action": "reverse",
        },
    )

    assert features["llm_v2_first_party_type"] == "federal_government"
    assert features["llm_v2_requested_action_target_side"] == "first_party"
    assert features["llm_v2_sg_side"] == "first_party"
    assert features["llm_v2_amicus_side"] == "second_party"
    assert features["llm_v2_sg_amicus_alignment"] == "opposed"
    assert features["llm_v2_sg_supports_requested_action"] == "same"
    assert features["llm_v2_domain_bucket"] == "coercive_government"
