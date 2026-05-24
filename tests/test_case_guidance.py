from __future__ import annotations

from scotus_sim.case_guidance import guidance_for_issue_tags
from scotus_sim.evaluation import case_prompt, justice_context_for_case, precedent_context_for_case


def test_personal_jurisdiction_registration_guidance_is_added():
    guidance = guidance_for_issue_tags(
        ["personal jurisdiction", "due process", "corporate registration"]
    )

    assert "fracture normal ideological blocs" in guidance
    assert "Pennsylvania Fire" in guidance
    assert "dormant Commerce Clause" in guidance


def test_agency_criminal_statutory_guidance_is_added():
    guidance = guidance_for_issue_tags(
        ["statutory interpretation", "criminal law", "agency", "rule of lenity"]
    )

    assert "Agency/criminal statutory-purpose caution" in guidance
    assert "functional statutory purpose" in guidance
    assert "government side as plausible" in guidance


def test_criminal_obstruction_guidance_is_added():
    guidance = guidance_for_issue_tags(
        ["statutory interpretation", "criminal law", "obstruction", "January 6"]
    )

    assert "Criminal obstruction statutory-purpose caution" in guidance
    assert "official-proceeding obstruction" in guidance
    assert "residual clause" in guidance


def test_criminal_restitution_ex_post_facto_guidance_is_added():
    guidance = guidance_for_issue_tags(
        ["criminal law", "restitution", "ex post facto"]
    )

    assert "Criminal restitution Ex Post Facto caution" in guidance
    assert "criminal judgment" in guidance
    assert "retroactive application increases punishment" in guidance


def test_candidate_election_standing_guidance_is_added():
    guidance = guidance_for_issue_tags(
        ["elections", "standing", "candidate standing"]
    )

    assert "Candidate election-standing caution" in guidance
    assert "Campaign-monitoring costs" in guidance
    assert "candidate side as plausible" in guidance


def test_erie_hanna_federal_rules_guidance_is_added():
    guidance = guidance_for_issue_tags(
        ["civil procedure", "erie", "hanna", "federal rules"]
    )

    assert "Erie/Hanna Federal Rules caution" in guidance
    assert "valid Federal Rule directly answers" in guidance
    assert "plaintiff side as plausible" in guidance


def test_removal_diversity_guidance_is_added():
    guidance = guidance_for_issue_tags(
        ["civil procedure", "removal", "diversity jurisdiction", "fraudulent joinder"]
    )

    assert "Removal/diversity jurisdiction caution" in guidance
    assert "nondiverse defendant" in guidance
    assert "remand/vacatur side as plausible" in guidance


def test_professional_speech_guidance_is_added():
    guidance = guidance_for_issue_tags(["free speech", "professional speech", "nifla"])

    assert "Professional-speech First Amendment caution" in guidance
    assert "NIFLA-style reasoning" in guidance
    assert "counselor side as plausible" in guidance


def test_cumulative_conviction_guidance_is_added():
    guidance = guidance_for_issue_tags(
        ["cumulative convictions", "double counting", "unit of prosecution"]
    )

    assert "Cumulative-conviction statutory-structure caution" in guidance
    assert "same act" in guidance
    assert "defendant side as plausible" in guidance


def test_aedpa_successive_petition_guidance_is_added():
    guidance = guidance_for_issue_tags(["aedpa", "successive petitions", "section 2255"])

    assert "AEDPA successive-petition caution" in guidance
    assert "jurisdictional gatekeeping" in guidance
    assert "government side as plausible" in guidance


def test_limited_no_conferral_guidance_is_added():
    guidance = guidance_for_issue_tags(
        ["sixth amendment", "right to counsel", "ongoing testimony"]
    )

    assert "Limited no-conferral trial-management caution" in guidance
    assert "total denial of counsel" in guidance
    assert "state side as plausible" in guidance


def test_federal_rules_direct_collision_guidance_is_added():
    guidance = guidance_for_issue_tags(
        ["federal rules", "shady grove", "rules enabling act", "pleading standards"]
    )

    assert "Federal Rules direct-collision caution" in guidance
    assert "Federal Rules 8, 9, 11, 12, and 56" in guidance
    assert "federal-court plaintiff side" in guidance


def test_case_prompt_omits_case_family_guidance_by_default():
    prompt = case_prompt(
        {
            "case_name": "Example",
            "facts": "Facts",
            "question": "Question",
            "legal_text": "Text",
            "precedents": "Pennsylvania Fire; Daimler",
            "lower_court_history": "History",
            "issue_tags": ["personal jurisdiction", "corporate registration"],
        }
    )

    assert "Case-family guidance:" not in prompt


def test_case_prompt_includes_case_family_guidance_when_enabled():
    prompt = case_prompt(
        {
            "case_name": "Example",
            "facts": "Facts",
            "question": "Question",
            "legal_text": "Text",
            "precedents": "Pennsylvania Fire; Daimler",
            "lower_court_history": "History",
            "issue_tags": ["personal jurisdiction", "corporate registration"],
        },
        include_case_guidance=True,
    )

    assert "Case-family guidance:" in prompt
    assert "historical consent doctrine" in prompt


def test_case_prompt_includes_optional_precedent_context(tmp_path):
    context = tmp_path / "mallory.md"
    context.write_text("Pennsylvania Fire excerpt summary.", encoding="utf-8")

    prompt = case_prompt(
        {
            "case_id": "example",
            "case_name": "Example",
            "facts": "Facts",
            "question": "Question",
            "legal_text": "Text",
            "precedents": "Pennsylvania Fire",
            "lower_court_history": "History",
            "issue_tags": [],
            "precedent_context_path": "mallory.md",
        },
        precedent_context_root=tmp_path,
    )

    assert "Pre-decision precedent context:" in prompt
    assert "Pennsylvania Fire excerpt summary." in prompt


def test_case_prompt_includes_matching_justice_context_only():
    case = {
        "case_id": "example",
        "case_name": "Example",
        "facts": "Facts",
        "question": "Question",
        "legal_text": "Text",
        "precedents": "Precedent",
        "lower_court_history": "History",
        "issue_tags": [],
        "justice_context": {
            "justice_a": ["Context A1", "Context A2"],
            "justice_b": "Context B",
        },
    }

    prompt = case_prompt(case, justice_slug="justice_a")

    assert "Justice-specific pre-decision context:" in prompt
    assert "Context A1" in prompt
    assert "Context A2" in prompt
    assert "Context B" not in prompt


def test_justice_context_rejects_non_object_context():
    try:
        justice_context_for_case({"case_id": "example", "justice_context": []}, "justice_a")
    except TypeError as exc:
        assert "justice_context" in str(exc)
    else:
        raise AssertionError("Expected malformed justice_context to raise TypeError")


def test_precedent_context_raises_for_missing_file(tmp_path):
    try:
        precedent_context_for_case(
            {"case_id": "example", "precedent_context_path": "missing.md"},
            precedent_context_root=tmp_path,
        )
    except FileNotFoundError as exc:
        assert "example" in str(exc)
    else:
        raise AssertionError("Expected missing precedent context to raise FileNotFoundError")
