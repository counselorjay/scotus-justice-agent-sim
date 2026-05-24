#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from scotus_sim.evaluation import write_jsonl


def target_rows(audit: dict, benchmark: str, target_type: str = "missing_text") -> list[dict]:
    for row in audit.get("benchmarks", []):
        if row.get("benchmark") != benchmark:
            continue
        key = "needs_text_collection" if target_type == "missing_text" else "needs_merits_pair_collection"
        return [
            {
                "case_id": target["case_id"],
                "case_name": target.get("case_name", ""),
                "decision_date": target.get("decision_date", ""),
                "docket_number": target.get("docket_number", ""),
                "target_reason": target_type,
                "target_source_benchmark": benchmark,
            }
            for target in row.get(key, [])
            if target.get("case_id") and target.get("docket_number")
        ]
    raise ValueError(f"Benchmark not found in audit: {benchmark}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build SCOTUS docket/text collection targets from a coverage audit.")
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--benchmark", required=True)
    parser.add_argument("--target-type", choices=["missing_text", "missing_merits_pair"], default="missing_text")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    audit = json.loads(args.audit.read_text(encoding="utf-8"))
    rows = target_rows(audit, args.benchmark, args.target_type)
    if args.limit is not None:
        rows = rows[: args.limit]
    write_jsonl(args.output, rows)
    print(
        json.dumps(
            {
                "benchmark": args.benchmark,
                "output": str(args.output),
                "rows": len(rows),
                "target_type": args.target_type,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
