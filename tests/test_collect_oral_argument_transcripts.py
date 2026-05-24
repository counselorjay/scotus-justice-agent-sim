from __future__ import annotations

import importlib.util
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "collect_oral_argument_transcripts.py"
    spec = importlib.util.spec_from_file_location("collect_oral_argument_transcripts", path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_parse_transcript_index_extracts_official_pdf_rows():
    module = load_script_module()
    html = """
    <table>
      <tr>
        <td style="text-align:left;">
          <span><a href="../argument_transcripts/2024/24-7_7j7a.pdf">24-7</a></span>
          <span>Diamond Alternative Energy, LLC v. EPA</span>
        </td>
        <td>04/23/25</td>
      </tr>
    </table>
    """

    rows = module.parse_transcript_index(
        html,
        2024,
        "https://www.supremecourt.gov/oral_arguments/argument_transcript/2024",
    )

    assert rows == [
        {
            "argument_date": "2025-04-23",
            "argument_date_raw": "04/23/25",
            "case_name_official": "Diamond Alternative Energy, LLC v. EPA",
            "docket_number": "24-7",
            "reliability_level": "official",
            "role": "oral_argument_transcript",
            "source": "supremecourt.gov",
            "term": 2024,
            "transcript_url": "https://www.supremecourt.gov/oral_arguments/argument_transcripts/2024/24-7_7j7a.pdf",
        }
    ]


def test_enrich_rows_maps_docket_to_case_without_download(tmp_path):
    module = load_script_module()
    rows = [
        {
            "argument_date": "2025-04-23",
            "case_name_official": "Diamond Alternative Energy, LLC v. EPA",
            "docket_number": "24-7",
            "role": "oral_argument_transcript",
            "source": "supremecourt.gov",
            "term": 2024,
            "transcript_url": "https://example.test/24-7.pdf",
        }
    ]
    case_map = {
        "247": [
            {
                "case_id": "scdbj_2024_24_7",
                "case_name": "DIAMOND ALTERNATIVE ENERGY LLC v. EPA",
                "decision_date": "2025-06-20",
                "docket_number": "24-7",
            }
        ]
    }

    enriched = module.enrich_rows(
        rows,
        case_map,
        pdf_root=tmp_path / "pdfs",
        text_root=tmp_path / "texts",
        download=False,
        extract=False,
        sleep_seconds=0,
    )

    assert enriched[0]["case_id"] == "scdbj_2024_24_7"
    assert enriched[0]["download_status"] == "metadata_only"
    assert enriched[0]["predecision_for_case"] is True
