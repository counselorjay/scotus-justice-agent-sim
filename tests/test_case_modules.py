from __future__ import annotations

from scotus_sim.case_modules import module_features, party_type


def test_party_type_detects_government_and_business():
    assert party_type("United States") == "federal_government"
    assert party_type("City of St. Louis") == "local_government"
    assert party_type("John Q. Hammons Fall 2006 LLC") == "business"


def test_module_features_extracts_current_packet_signals():
    case = {
        "case_id": "example",
        "case_name": "Muldrow v. City of St. Louis",
        "facts": "Employee sought damages after transfer.",
        "question": "Does Title VII prohibit discrimination in transfer decisions?",
        "issue_tags": ["civil procedure"],
        "lower_court_history": {
            "ID": 13,
            "name": "United States Court of Appeals for the Eighth Circuit",
        },
        "precedents": "Not provided in this held-out seed.",
    }

    features = module_features(case)

    assert features["first_party_type_det"] == "individual"
    assert features["second_party_type_det"] == "local_government"
    assert features["government_side_det"] == "second_party"
    assert features["legal_axis_det"] == "statutory"
    assert features["lower_court_family"] == "federal_circuit"
    assert features["lower_court_circuit"] == "eighth"
    assert features["precedents_available"] == "false"
