from __future__ import annotations

from argparse import Namespace

import requests

from scotus_sim.collect_case_documents import classify_role, collect_cases, parse_docket


def test_parse_docket_extracts_lower_court_and_documents():
    html = """
    <html><body>
      Docket for 22-193
      Lower Ct: United States Court of Appeals for the Eighth Circuit
      Case Numbers: (20-2975)
      Decision Date: April 4, 2022
      <table>
        <tr>
          <td>Aug 28 2023 Brief of petitioner Jatonya Clayborn Muldrow filed.
          <a href="/DocketPDF/22/22-193/1/202308281200.pdf">Main Document</a></td>
        </tr>
        <tr>
          <td>Oct 11 2023 Brief of respondent City of St. Louis filed.
          <a href="/DocketPDF/22/22-193/2/202310111200.pdf">Main Document</a></td>
        </tr>
      </table>
    </body></html>
    """
    case = {"case_id": "muldrow", "case_name": "Muldrow", "docket_number": "22-193"}

    summary, docs = parse_docket(case, html, "https://www.supremecourt.gov/search.aspx?x=1")

    assert summary["lower_court"] == "United States Court of Appeals for the Eighth Circuit"
    assert summary["lower_court_case_numbers"] == "(20-2975)"
    assert summary["lower_court_decision_date"] == "April 4, 2022"
    assert [doc.role for doc in docs] == ["merits_brief_petitioner", "merits_brief_respondent"]
    assert docs[0].document_url.startswith("https://www.supremecourt.gov/DocketPDF/")


def test_classify_role_orders_amicus_before_petitioner_text():
    role = classify_role("Main Document", "Brief amici curiae of Professors in support of petitioner filed.")

    assert role == "amicus_brief"


def test_collect_cases_can_continue_and_write_incrementally(tmp_path, monkeypatch):
    cases_path = tmp_path / "cases.jsonl"
    cases_path.write_text(
        '{"case_id":"ok","case_name":"OK","docket_number":"1-1"}\n'
        '{"case_id":"blocked","case_name":"Blocked","docket_number":"1-2"}\n',
        encoding="utf-8",
    )
    html = """
    <html><body>
      Lower Ct: Test Court
      Case Numbers: (1)
      Decision Date: January 1, 2024
      <table>
        <tr><td>Jan 01 2024 Brief of petitioner filed.
          <a href="/DocketPDF/1/1-1/1/pet.pdf">Main Document</a></td></tr>
      </table>
    </body></html>
    """

    def fake_fetch_text(_session, url):
        if "1-2" in url:
            raise requests.RequestException("blocked")
        return html

    monkeypatch.setattr("scotus_sim.collect_case_documents.fetch_text", fake_fetch_text)

    args = Namespace(
        cases=[cases_path],
        continue_on_error=True,
        delay_seconds=0,
        download_pdfs=False,
        error_output=tmp_path / "errors.json",
        incremental_write=True,
        limit=None,
        output=tmp_path / "docs.jsonl",
        output_root=tmp_path / "dockets",
        skip_role=["filing_metadata"],
        summary_output=tmp_path / "summaries.json",
    )

    rows = collect_cases(args)

    assert len(rows) == 1
    assert args.output.exists()
    assert args.summary_output.exists()
    assert args.error_output.exists()
