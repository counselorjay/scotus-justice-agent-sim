#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, write_jsonl
from scotus_sim.split_report import summarize_split


def decision_year(case: dict) -> str:
    value = str(case.get("decision_date") or "")
    return value[:4] if len(value) >= 4 else "unknown"


def read_unique_cases(paths: list[Path]) -> list[dict]:
    seen = set()
    cases = []
    for path in paths:
        for case in read_jsonl(path):
            case_id = case["case_id"]
            if case_id in seen:
                continue
            seen.add(case_id)
            row = dict(case)
            row["_source_path"] = str(path)
            cases.append(row)
    cases.sort(key=lambda case: (str(case.get("decision_date", "")), case["case_id"]))
    return cases


def build_year_groups(cases: list[dict]) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for case in cases:
        groups[decision_year(case)].append(case)
    return dict(sorted(groups.items()))


def build_folds(cases: list[dict], min_train_years: int = 1) -> list[dict]:
    groups = build_year_groups(cases)
    years = [year for year in groups if year != "unknown"]
    folds = []
    for index, year in enumerate(years):
        train_years = years[:index]
        if len(train_years) < min_train_years:
            continue
        train_cases = [case for train_year in train_years for case in groups[train_year]]
        test_cases = groups[year]
        folds.append(
            {
                "fold_id": f"rolling_year_{year}",
                "test_case_count": len(test_cases),
                "test_case_ids": [case["case_id"] for case in test_cases],
                "test_summary": summarize_split(test_cases),
                "test_year": year,
                "train_case_count": len(train_cases),
                "train_case_ids": [case["case_id"] for case in train_cases],
                "train_summary": summarize_split(train_cases),
                "train_years": train_years,
            }
        )
    return folds


def manifest_for_cases(cases: list[dict], min_train_years: int, benchmark_id: str = "rolling_benchmark_v1") -> dict:
    groups = build_year_groups(cases)
    year_summaries = {
        year: summarize_split(year_cases)
        for year, year_cases in groups.items()
    }
    folds = build_folds(cases, min_train_years=min_train_years)
    return {
        "benchmark_id": benchmark_id,
        "case_count": len(cases),
        "fold_count": len(folds),
        "folds": folds,
        "min_train_years": min_train_years,
        "notes": [
            "This is a rolling-year validation harness over currently available benchmark packets.",
            "It is not yet a broad SCDB/Oyez multi-term benchmark.",
            "Use train years strictly before the test year to mimic real forecasting.",
        ],
        "source_paths": sorted({case.get("_source_path", "") for case in cases}),
        "year_counts": {year: len(year_cases) for year, year_cases in groups.items()},
        "year_summaries": year_summaries,
    }


def write_fold_case_files(folds: list[dict], cases: list[dict], output_dir: Path) -> None:
    by_id = {case["case_id"]: {key: value for key, value in case.items() if key != "_source_path"} for case in cases}
    output_dir.mkdir(parents=True, exist_ok=True)
    for fold in folds:
        train_rows = [by_id[case_id] for case_id in fold["train_case_ids"]]
        test_rows = [by_id[case_id] for case_id in fold["test_case_ids"]]
        write_jsonl(output_dir / f"{fold['fold_id']}_train.jsonl", train_rows)
        write_jsonl(output_dir / f"{fold['fold_id']}_test.jsonl", test_rows)


def render_markdown(manifest: dict) -> str:
    lines = [
        f"# {str(manifest.get('benchmark_id', 'rolling_benchmark')).replace('_', ' ').title()}",
        "",
        f"- Cases: {manifest['case_count']}",
        f"- Folds: {manifest['fold_count']}",
        f"- Minimum prior train years: {manifest['min_train_years']}",
        "",
        "## Year Counts",
        "",
    ]
    for year, count in manifest["year_counts"].items():
        summary = manifest["year_summaries"][year]
        null = summary["null_baselines"]["always_first_party"]
        warnings = ", ".join(summary["warnings"]) if summary["warnings"] else "none"
        lines.append(
            f"- {year}: {count} cases, always-first {null['correct']}/{null['total']}, warnings: {warnings}"
        )
    lines.extend(["", "## Folds", ""])
    for fold in manifest["folds"]:
        null = fold["test_summary"]["null_baselines"]["always_first_party"]
        warnings = ", ".join(fold["test_summary"]["warnings"]) if fold["test_summary"]["warnings"] else "none"
        lines.append(
            f"- {fold['fold_id']}: train years {', '.join(fold['train_years'])}; "
            f"test cases {fold['test_case_count']}; always-first {null['correct']}/{null['total']}; "
            f"warnings: {warnings}"
        )
    lines.extend(["", "## Notes", ""])
    lines.extend(f"- {note}" for note in manifest["notes"])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build rolling-year benchmark fold metadata.")
    parser.add_argument("--cases", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--fold-case-dir", type=Path, required=True)
    parser.add_argument("--min-train-years", type=int, default=1)
    parser.add_argument("--benchmark-id", default="rolling_benchmark_v1")
    args = parser.parse_args()

    cases = read_unique_cases(args.cases)
    manifest = manifest_for_cases(cases, min_train_years=args.min_train_years, benchmark_id=args.benchmark_id)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(manifest), encoding="utf-8")
    write_fold_case_files(manifest["folds"], cases, args.fold_case_dir)
    print(
        json.dumps(
            {
                "case_count": manifest["case_count"],
                "fold_case_dir": str(args.fold_case_dir),
                "fold_count": manifest["fold_count"],
                "markdown": str(args.markdown_output),
                "output": str(args.output),
                "year_counts": manifest["year_counts"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
