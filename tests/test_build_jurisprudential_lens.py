from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_jurisprudential_lens.py"
    spec = importlib.util.spec_from_file_location("build_jurisprudential_lens", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_activated_methods_detects_text_history_and_agency():
    module = load_script_module()
    case = {
        "case_name": "Example",
        "facts": "The agency adopted a regulation.",
        "question": "Does the statutory text and historical tradition permit the agency action?",
        "legal_text": "Section 1 of the Act",
        "issue_tags": ["administrative law"],
    }

    activations = module.activated_methods(case)

    assert "textualism" in activations
    assert "history_tradition" in activations
    assert "agency_skepticism" in activations


def test_case_feature_row_contains_per_justice_lens_features():
    module = load_script_module()
    row = module.case_feature_row(
        {
            "case_id": "example",
            "case_name": "Example",
            "question": "Does the statutory text, history, and agency regulation violate separation of powers?",
            "facts": "",
            "legal_text": "The Act delegates authority to the agency.",
            "issue_tags": ["administrative law"],
        }
    )

    features = row["features"]
    assert "_justice_features" in features
    assert "john_roberts" in features["_justice_features"]
    assert "clarence_thomas" in features["_justice_features"]
    assert any(key.endswith("_fit") for key in features["_justice_features"]["clarence_thomas"])


def test_fit_bucket_combines_activation_and_weight():
    module = load_script_module()

    assert module.fit_bucket(5, "high") == "strong"
    assert module.fit_bucket(3, "medium") == "weak"
    assert module.fit_bucket(1, "medium") == "none"
