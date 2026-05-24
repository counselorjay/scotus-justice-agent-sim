from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import date
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, score_predictions
from scotus_sim.models import repo_path


def parse_iso_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def normalized_case_tokens(case_name: str) -> set[str]:
    generic_party_tokens = {
        "board",
        "city",
        "commission",
        "department",
        "director",
        "federal",
        "government",
        "inc",
        "llc",
        "secretary",
        "state",
        "states",
        "the",
        "united",
    }
    tokens = []
    for raw in case_name.lower().replace(".", " ").replace(",", " ").split():
        token = "".join(ch for ch in raw if ch.isalnum())
        if len(token) > 2 and token not in generic_party_tokens:
            tokens.append(token)
    return set(tokens)


def source_mentions_case(source_title: str, case_name: str) -> bool:
    title_tokens = normalized_case_tokens(source_title)
    case_tokens = normalized_case_tokens(case_name)
    if not title_tokens or not case_tokens:
        return False
    if title_tokens == case_tokens:
        return True
    overlap = title_tokens & case_tokens
    geographic_tokens = {
        "alabama",
        "alaska",
        "arizona",
        "arkansas",
        "california",
        "carolina",
        "colorado",
        "connecticut",
        "dakota",
        "delaware",
        "florida",
        "georgia",
        "hawaii",
        "idaho",
        "illinois",
        "indiana",
        "iowa",
        "jersey",
        "kansas",
        "kentucky",
        "louisiana",
        "maine",
        "maryland",
        "massachusetts",
        "michigan",
        "minnesota",
        "mississippi",
        "missouri",
        "montana",
        "nebraska",
        "nevada",
        "new",
        "ohio",
        "oklahoma",
        "oregon",
        "pennsylvania",
        "rhode",
        "tennessee",
        "texas",
        "utah",
        "vermont",
        "virginia",
        "washington",
        "wisconsin",
        "wyoming",
        "york",
    }
    if overlap and overlap <= geographic_tokens:
        return False
    return len(overlap) >= 2


def audit_predictions(prediction_rows: list[dict], case_rows: list[dict], prior_rows: list[dict] | None = None) -> dict:
    cases = {row["case_id"]: row for row in case_rows}
    prior_case_ids = {row["case_id"] for row in prior_rows or []}
    score = score_predictions(prediction_rows)
    source_date_leaks = []
    same_case_source_flags = []
    missing_cases = []
    splice_sources = Counter(row.get("splice_source", "unlabeled") for row in prediction_rows)

    for row in prediction_rows:
        case = cases.get(row.get("case_id"))
        if not case:
            missing_cases.append({"case_id": row.get("case_id"), "justice_slug": row.get("justice_slug")})
            continue
        decision_date = parse_iso_date(row.get("decision_date") or case.get("decision_date"))
        for source in row.get("retrieved_sources", []):
            source_date = parse_iso_date(source.get("date"))
            source_title = source.get("title", "")
            if source_date and decision_date and source_date > decision_date:
                source_date_leaks.append(
                    {
                        "case_id": row["case_id"],
                        "justice_slug": row["justice_slug"],
                        "decision_date": decision_date.isoformat(),
                        "source_date": source_date.isoformat(),
                        "source_title": source_title,
                        "source_url": source.get("url", ""),
                    }
                )
            if source_mentions_case(source_title, case.get("case_name", "")):
                same_case_source_flags.append(
                    {
                        "case_id": row["case_id"],
                        "justice_slug": row["justice_slug"],
                        "case_name": case.get("case_name", ""),
                        "source_date": source.get("date", ""),
                        "source_title": source_title,
                        "source_url": source.get("url", ""),
                    }
                )

    tuned_rows = [
        {
            "case_id": row.get("case_id"),
            "justice_slug": row.get("justice_slug"),
            "splice_source": row.get("splice_source"),
        }
        for row in prediction_rows
        if row.get("splice_source") not in {None, "", "baseline", "unlabeled"}
    ]
    case_ids = {row.get("case_id") for row in prediction_rows}
    unseen_guard_failures = build_unseen_guard_failures(
        tuned_rows=tuned_rows,
        source_date_leaks=source_date_leaks,
        same_case_source_flags=same_case_source_flags,
        prior_case_overlap=case_ids & prior_case_ids,
        missing_cases=missing_cases,
    )
    return {
        "overall": score["overall"],
        "row_count": len(prediction_rows),
        "case_count": len(case_ids),
        "prior_case_overlap": sorted(case_ids & prior_case_ids),
        "prior_case_overlap_count": len(case_ids & prior_case_ids),
        "splice_sources": dict(sorted(splice_sources.items())),
        "tuned_row_count": len(tuned_rows),
        "tuned_rows": tuned_rows,
        "missing_case_rows": missing_cases,
        "source_date_leak_count": len(source_date_leaks),
        "source_date_leaks": source_date_leaks,
        "same_case_source_flag_count": len(same_case_source_flags),
        "same_case_source_flags": same_case_source_flags,
        "warnings": build_warnings(len(tuned_rows), source_date_leaks, same_case_source_flags, missing_cases),
        "unseen_guard_pass": not unseen_guard_failures,
        "unseen_guard_failures": unseen_guard_failures,
    }


def build_unseen_guard_failures(
    tuned_rows: list[dict],
    source_date_leaks: list[dict],
    same_case_source_flags: list[dict],
    prior_case_overlap: set[str],
    missing_cases: list[dict],
) -> list[str]:
    failures = []
    if tuned_rows:
        failures.append(f"{len(tuned_rows)} prediction rows have splice/intervention labels.")
    if source_date_leaks:
        failures.append(f"{len(source_date_leaks)} retrieved sources are dated after the relevant decision date.")
    if same_case_source_flags:
        failures.append(f"{len(same_case_source_flags)} retrieved source titles appear to mention the evaluated case.")
    if prior_case_overlap:
        failures.append(f"{len(prior_case_overlap)} evaluated cases overlap with the prior/training case file.")
    if missing_cases:
        failures.append(f"{len(missing_cases)} prediction rows are missing from the case file.")
    return failures


def build_warnings(
    tuned_row_count: int,
    source_date_leaks: list[dict],
    same_case_source_flags: list[dict],
    missing_cases: list[dict],
) -> list[str]:
    warnings = []
    if tuned_row_count:
        warnings.append(
            "This prediction artifact contains row-level splices/interventions; treat accuracy as tuned-holdout accuracy, not unseen predictive accuracy."
        )
    if source_date_leaks:
        warnings.append("Some retrieved sources are dated after the relevant decision date.")
    if same_case_source_flags:
        warnings.append("Some retrieved source titles mention the evaluated case name; manually inspect for post-decision leakage.")
    if missing_cases:
        warnings.append("Some prediction rows could not be matched to the case file.")
    return warnings


def render_markdown(report: dict, predictions: Path, cases: Path, prior_cases: Path | None) -> str:
    overall = report["overall"]
    lines = [
        "# SCOTUS Evaluation Leakage/Overfit Audit",
        "",
        f"- Predictions: `{predictions}`",
        f"- Cases: `{cases}`",
        f"- Prior cases: `{prior_cases}`" if prior_cases else "- Prior cases: not provided",
        f"- Score: {overall['correct']}/{overall['total']} ({overall['accuracy']:.2%})",
        f"- Rows: {report['row_count']}",
        f"- Cases: {report['case_count']}",
        f"- Tuned/spliced rows: {report['tuned_row_count']}",
        f"- Post-decision source-date flags: {report['source_date_leak_count']}",
        f"- Same-case source-title flags: {report['same_case_source_flag_count']}",
        f"- Prior-case overlap: {len(report['prior_case_overlap'])}",
        f"- Unseen guard pass: {'yes' if report['unseen_guard_pass'] else 'no'}",
        "",
        "## Warnings",
        "",
    ]
    if report["warnings"]:
        lines.extend(f"- {warning}" for warning in report["warnings"])
    else:
        lines.append("- No audit warnings.")
    lines.extend(["", "## Unseen Guard", ""])
    if report["unseen_guard_failures"]:
        for failure in report["unseen_guard_failures"]:
            lines.append(f"- FAIL: {failure}")
    else:
        lines.append("- PASS: no splice labels, leakage flags, prior overlap, or missing case rows.")
    lines.extend(["", "## Splice Sources", ""])
    for source, count in sorted(report["splice_sources"].items()):
        lines.append(f"- `{source}`: {count}")
    lines.extend(["", "## Tuned Rows", ""])
    if report["tuned_rows"]:
        for row in report["tuned_rows"]:
            lines.append(f"- `{row['case_id']}` / `{row['justice_slug']}`: `{row['splice_source']}`")
    else:
        lines.append("- None.")
    lines.extend(["", "## Source-Date Flags", ""])
    if report["source_date_leaks"]:
        for item in report["source_date_leaks"][:50]:
            lines.append(
                f"- `{item['case_id']}` / `{item['justice_slug']}`: {item['source_date']} after {item['decision_date']}, {item['source_title']}"
            )
    else:
        lines.append("- None.")
    lines.extend(["", "## Same-Case Source Flags", ""])
    if report["same_case_source_flags"]:
        for item in report["same_case_source_flags"][:50]:
            lines.append(f"- `{item['case_id']}` / `{item['justice_slug']}`: {item['source_title']}")
    else:
        lines.append("- None.")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The audit separates tuned-holdout performance from the next research question. A 100% tuned artifact is useful as a library of discovered interventions, but the next credible accuracy claim needs a fresh unseen split or a frozen policy replay that does not inspect its misses before scoring.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit SCOTUS prediction artifacts for tuning and leakage risks.")
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--prior-cases", type=Path, default=None)
    parser.add_argument("--output-json", type=Path, default=repo_path("output", "leakage_overfit_audit.json"))
    parser.add_argument("--output-md", type=Path, default=repo_path("docs", "leakage_overfit_audit.md"))
    parser.add_argument(
        "--require-unseen-guard",
        action="store_true",
        help="Exit non-zero if the audited artifact has tuning, leakage, prior-overlap, or missing-case flags.",
    )
    args = parser.parse_args()

    prior_rows = read_jsonl(args.prior_cases) if args.prior_cases else []
    report = audit_predictions(read_jsonl(args.predictions), read_jsonl(args.cases), prior_rows)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.write_text(render_markdown(report, args.predictions, args.cases, args.prior_cases), encoding="utf-8")
    print(json.dumps({"output_json": str(args.output_json), "output_md": str(args.output_md), **report["overall"]}, indent=2))
    if args.require_unseen_guard and not report["unseen_guard_pass"]:
        raise SystemExit("Unseen guard failed: " + "; ".join(report["unseen_guard_failures"]))


if __name__ == "__main__":
    main()
