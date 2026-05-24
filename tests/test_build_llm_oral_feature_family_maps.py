from scripts.build_llm_oral_feature_family_maps import family_rows


def test_family_rows_keeps_only_requested_features():
    rows = [
        {
            "case_id": "a",
            "feature_schema": "base",
            "features": {
                "llm_oral_confidence": "medium",
                "llm_oral_petitioner_skepticism": "high",
            },
        }
    ]

    output = family_rows(rows, "confidence_only", ["llm_oral_confidence"])

    assert output[0]["feature_schema"] == "base_confidence_only"
    assert output[0]["features"] == {"llm_oral_confidence": "medium"}
