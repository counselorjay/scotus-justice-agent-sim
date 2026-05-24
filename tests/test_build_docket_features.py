from __future__ import annotations

import importlib.util
from datetime import date
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_docket_features.py"
    spec = importlib.util.spec_from_file_location("build_docket_features", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_build_features_excludes_post_decision_docket_rows():
    module = load_script_module()
    documents = [
        {
            "case_id": "sample",
            "event_date": "Jan 01 2024",
            "role": "merits_brief_petitioner",
        },
        {
            "case_id": "sample",
            "event_date": "Mar 01 2024",
            "role": "amicus_brief",
        },
    ]
    text_rows = [
        {
            "case_id": "sample",
            "event_date": "Jan 01 2024",
            "role": "merits_brief_petitioner",
            "text_char_count": 50000,
        },
        {
            "case_id": "sample",
            "event_date": "Mar 01 2024",
            "role": "amicus_brief",
            "text_char_count": 50000,
        },
    ]
    summaries = [{"case_id": "sample", "case_name": "Sample", "lower_court": "United States Court of Appeals for the Ninth Circuit"}]

    rows = module.build_features(
        documents,
        summaries,
        text_rows,
        decision_dates={"sample": date(2024, 2, 1)},
        feature_schema="docket_features_v2_predecision",
    )

    features = rows[0]["features"]
    assert rows[0]["feature_schema"] == "docket_features_v2_predecision"
    assert features["merits_petitioner_brief_available"] == "true"
    assert features["amicus_brief_count_bucket"] == "none"
    assert features["brief_text_volume_bucket"] == "low"
    assert features["uses_predecision_docket_filter"] == "true"
