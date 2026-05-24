from __future__ import annotations

from scotus_sim.structured_model import (
    build_examples,
    feature_names,
    predict_probability,
    prune_examples,
    run_gate,
    run_selector,
    train_logistic,
)


def test_feature_names_include_justice_issue_and_case_features():
    case = {
        "issue_tags": ["Criminal Law"],
        "lower_court_history": "Ninth Circuit",
        "case_features": {"government_side": "second_party"},
    }

    features = feature_names(case, "justice_a")

    assert "justice=justice_a" in features
    assert "issue=criminal_law" in features
    assert "justice_issue=justice_a|criminal_law" in features
    assert "case_feature=government_side=second_party" in features


def test_feature_names_can_limit_feature_families():
    case = {
        "issue_tags": ["Criminal Law"],
        "lower_court_history": "Ninth Circuit",
        "case_features": {"government_side": "second_party"},
    }

    features = feature_names(case, "justice_a", feature_families={"justice", "justice_issue"})

    assert features == ["bias", "justice=justice_a", "justice_issue=justice_a|criminal_law"]


def test_feature_names_ignore_split_administration_tags():
    case = {"issue_tags": ["holdout", "unseen-v8", "oyez-derived", "Civil Procedure"]}

    features = feature_names(case, "justice_a", feature_families={"issue"})

    assert features == ["bias", "issue=civil_procedure"]


def test_feature_names_includes_current_justice_lens_features_only():
    case = {
        "case_features": {
            "case_axis": "statutory",
            "_justice_features": {
                "john_roberts": {"method_fit": "institutionalist_high"},
                "elena_kagan": {"method_fit": "contextualist_high"},
            },
        },
    }

    features = feature_names(case, "john_roberts", feature_families={"case_feature", "justice_case_feature"})

    assert "case_feature=case_axis=statutory" in features
    assert "case_feature=justice_lens_method_fit=institutionalist_high" in features
    assert "case_feature=justice_lens_method_fit=contextualist_high" not in features
    assert "justice_case_feature=john_roberts|justice_lens_method_fit=institutionalist_high" in features


def test_train_logistic_learns_repeated_feature_signal():
    cases = [
        {
            "issue_tags": ["speech"],
            "actual_votes": {"justice_a": "first_party"},
        },
        {
            "issue_tags": ["speech"],
            "actual_votes": {"justice_a": "first_party"},
        },
        {
            "issue_tags": ["tax"],
            "actual_votes": {"justice_a": "second_party"},
        },
        {
            "issue_tags": ["tax"],
            "actual_votes": {"justice_a": "second_party"},
        },
    ]
    examples, allowed = prune_examples(build_examples(cases), min_support=1)
    weights = train_logistic(examples, epochs=80, learning_rate=0.1, l2=0.01)

    speech_probability = predict_probability(
        feature_names({"issue_tags": ["speech"]}, "justice_a"), weights, allowed
    )
    tax_probability = predict_probability(
        feature_names({"issue_tags": ["tax"]}, "justice_a"), weights, allowed
    )

    assert speech_probability > tax_probability


def test_run_gate_uses_structured_only_when_confident(tmp_path):
    fallback = tmp_path / "fallback.jsonl"
    structured = tmp_path / "structured.jsonl"
    output = tmp_path / "gated.jsonl"
    fallback.write_text(
        '{"case_id":"a","justice_slug":"j","predicted_vote":"first_party","actual_vote":"second_party","confidence":0.5,"model":"null"}\n'
        '{"case_id":"b","justice_slug":"j","predicted_vote":"first_party","actual_vote":"first_party","confidence":0.5,"model":"null"}\n',
        encoding="utf-8",
    )
    structured.write_text(
        '{"case_id":"a","justice_slug":"j","predicted_vote":"second_party","actual_vote":"second_party","confidence":0.7,"model":"structured"}\n'
        '{"case_id":"b","justice_slug":"j","predicted_vote":"second_party","actual_vote":"first_party","confidence":0.55,"model":"structured"}\n',
        encoding="utf-8",
    )

    class Args:
        pass

    Args.fallback_predictions = fallback
    Args.structured_predictions = structured
    Args.min_structured_confidence = 0.6
    Args.min_confidence_edge = -1.0
    Args.model_name = "gate"
    Args.output = output

    rows = run_gate(Args)

    assert [row["gate_source"] for row in rows] == ["structured", "fallback"]
    assert [row["correct"] for row in rows] == [True, True]


def test_run_selector_chooses_candidate_from_validation_split(tmp_path):
    training = tmp_path / "training.jsonl"
    validation = tmp_path / "validation.jsonl"
    target = tmp_path / "target.jsonl"
    output = tmp_path / "predictions.jsonl"
    manifest = tmp_path / "manifest.json"

    training.write_text(
        '{"case_id":"t1","case_name":"T1","decision_date":"2020-01-01","issue_tags":["speech"],"actual_votes":{"john_roberts":"first_party"}}\n'
        '{"case_id":"t2","case_name":"T2","decision_date":"2020-01-02","issue_tags":["tax"],"actual_votes":{"john_roberts":"second_party"}}\n',
        encoding="utf-8",
    )
    validation.write_text(
        '{"case_id":"v1","case_name":"V1","decision_date":"2021-01-01","issue_tags":["speech"],"actual_votes":{"john_roberts":"first_party"}}\n'
        '{"case_id":"v2","case_name":"V2","decision_date":"2021-01-02","issue_tags":["tax"],"actual_votes":{"john_roberts":"second_party"}}\n',
        encoding="utf-8",
    )
    target.write_text(
        '{"case_id":"x1","case_name":"X1","decision_date":"2022-01-01","issue_tags":["speech"],"actual_votes":{"john_roberts":"first_party"}}\n',
        encoding="utf-8",
    )

    class Args:
        pass

    Args.cases = target
    Args.training_cases = [training]
    Args.selector_validation_cases = [validation]
    Args.case_features = None
    Args.output = output
    Args.manifest_output = manifest
    Args.candidate = ["justice_only", "issue_only"]
    Args.selector_null_predictions = []
    Args.target_null_predictions = None
    Args.min_selector_null_margin = 0
    Args.epochs = 80
    Args.learning_rate = 0.1
    Args.l2 = 0.01
    Args.min_feature_support = 1
    Args.model_name = "selector_test"

    rows, selector_manifest = run_selector(Args)

    assert selector_manifest["selected_candidate"] == "issue_only"
    assert rows[0]["predicted_vote"] == "first_party"
    assert manifest.exists()


def test_run_selector_falls_back_to_null_when_margin_too_small(tmp_path):
    training = tmp_path / "training.jsonl"
    validation = tmp_path / "validation.jsonl"
    target = tmp_path / "target.jsonl"
    validation_null = tmp_path / "validation_null.jsonl"
    target_null = tmp_path / "target_null.jsonl"
    output = tmp_path / "predictions.jsonl"
    manifest = tmp_path / "manifest.json"

    training.write_text(
        '{"case_id":"t1","case_name":"T1","decision_date":"2020-01-01","issue_tags":["speech"],"actual_votes":{"john_roberts":"first_party"}}\n',
        encoding="utf-8",
    )
    validation.write_text(
        '{"case_id":"v1","case_name":"V1","decision_date":"2021-01-01","issue_tags":["speech"],"actual_votes":{"john_roberts":"first_party"}}\n',
        encoding="utf-8",
    )
    target.write_text(
        '{"case_id":"x1","case_name":"X1","decision_date":"2022-01-01","issue_tags":["speech"],"actual_votes":{"john_roberts":"first_party"}}\n',
        encoding="utf-8",
    )
    validation_null.write_text(
        '{"case_id":"v1","justice_slug":"john_roberts","predicted_vote":"first_party","actual_vote":"first_party","confidence":1.0,"model":"always_first"}\n',
        encoding="utf-8",
    )
    target_null.write_text(
        '{"case_id":"x1","justice_slug":"john_roberts","predicted_vote":"first_party","actual_vote":"first_party","confidence":1.0,"model":"always_first"}\n',
        encoding="utf-8",
    )

    class Args:
        pass

    Args.cases = target
    Args.training_cases = [training]
    Args.selector_validation_cases = [validation]
    Args.case_features = None
    Args.output = output
    Args.manifest_output = manifest
    Args.candidate = ["issue_only"]
    Args.selector_null_predictions = [validation_null]
    Args.target_null_predictions = target_null
    Args.min_selector_null_margin = 1
    Args.epochs = 60
    Args.learning_rate = 0.1
    Args.l2 = 0.01
    Args.min_feature_support = 1
    Args.model_name = "selector_null_guard_test"

    rows, selector_manifest = run_selector(Args)

    assert selector_manifest["selected_candidate"] == "__null__"
    assert selector_manifest["selected_candidate_margin_over_null"] == 0
    assert rows[0]["selector_source_model"] == "always_first"
