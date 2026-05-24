from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_local_docket_manifest.py"
    spec = importlib.util.spec_from_file_location("build_local_docket_manifest", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_expected_pdf_path_matches_collector_naming(tmp_path):
    module = load_script_module()
    row = {
        "case_id": "case",
        "document_label": "Main Document",
        "document_url": "https://example.test/doc.pdf",
        "event_date": "Jan 01 2024",
        "role": "amicus_brief",
    }

    path = module.expected_pdf_path(tmp_path, row)

    assert path.parent == tmp_path / "case" / "pdfs"
    assert path.name.startswith("jan_01_2024_amicus_brief_main_document_")


def test_build_local_manifest_reports_missing_html(tmp_path):
    module = load_script_module()

    documents, summaries, audit = module.build_local_manifest(
        [{"case_id": "case", "case_name": "Case", "docket_number": "1-1"}],
        tmp_path,
        {"filing_metadata"},
    )

    assert documents == []
    assert summaries == []
    assert audit["missing_html"] == ["case"]
