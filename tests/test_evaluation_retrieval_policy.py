from __future__ import annotations

from argparse import Namespace

from scotus_sim.evaluation import retrieval_policy_for_case


def test_retrieval_policy_uses_default_capped_retrieval():
    case = {"issue_tags": ["administrative law", "standing"]}
    args = Namespace(
        diversify_documents=True,
        retrieval_max_chunks_per_document=2,
        uncapped_issue_tag=[],
    )

    assert retrieval_policy_for_case(case, args) == (True, 2)


def test_retrieval_policy_can_uncap_selected_issue_tags():
    case = {"issue_tags": ["Takings", "property rights"]}
    args = Namespace(
        diversify_documents=True,
        retrieval_max_chunks_per_document=2,
        uncapped_issue_tag=["takings"],
    )

    assert retrieval_policy_for_case(case, args) == (False, 2)
