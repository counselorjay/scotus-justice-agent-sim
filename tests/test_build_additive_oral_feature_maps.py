from scripts.build_additive_oral_feature_maps import filter_rich_features, merge_rows, rich_family


def test_rich_family_classifies_density_and_balance():
    assert rich_family("oral_argument_petitioner_pressure_density") == "density"
    assert rich_family("oral_argument_side_skepticism_balance") == "balance"


def test_filter_rich_features_no_density():
    features = {
        "a_density": "high",
        "side_balance": "petitioner_more",
        "speaker_event_bucket": "medium",
    }

    filtered = filter_rich_features(features, "no_density")

    assert "a_density" not in filtered
    assert "side_balance" in filtered


def test_merge_rows_prefixes_rich_features():
    v1 = {"case_id": "case-1", "features": {"oral_argument_available": "true"}}
    rich = {"case_id": "case-1", "features": {"side_balance": "balanced"}}

    merged = merge_rows(v1, rich, mode="all")

    assert merged["features"]["oral_argument_available"] == "true"
    assert merged["features"]["rich_side_balance"] == "balanced"
