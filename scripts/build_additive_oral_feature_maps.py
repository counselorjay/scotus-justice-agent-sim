#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, write_jsonl


def rows_by_case(path: Path) -> dict[str, dict]:
    return {row["case_id"]: row for row in read_jsonl(path)}


def rich_family(key: str) -> str:
    if key.endswith("_density") or "density" in key:
        return "density"
    if key.endswith("_balance") or "balance" in key:
        return "balance"
    if "advocate_words" in key or "speaker_event" in key or "section" in key:
        return "volume_structure"
    if "skepticism" in key:
        return "skepticism"
    return "other"


def filter_rich_features(features: dict, mode: str) -> dict:
    if mode == "all":
        return dict(features)
    if mode == "no_density":
        return {key: value for key, value in features.items() if rich_family(key) != "density"}
    if mode == "balance_only":
        return {key: value for key, value in features.items() if rich_family(key) == "balance"}
    raise ValueError(f"unknown mode: {mode}")


def merge_rows(v1_row: dict, rich_row: dict | None, *, mode: str) -> dict:
    merged = dict(v1_row)
    features = dict(v1_row.get("features", {}))
    if rich_row:
        for key, value in filter_rich_features(rich_row.get("features", {}), mode).items():
            features[f"rich_{key}"] = value
    merged["features"] = features
    merged["feature_schema"] = f"oral_argument_features_v1_plus_rich_side_{mode}"
    return merged


def build_maps(v1_path: Path, rich_path: Path, output_dir: Path) -> dict[str, Path]:
    v1_rows = read_jsonl(v1_path)
    rich_rows = rows_by_case(rich_path)
    outputs = {}
    for mode in ["all", "no_density", "balance_only"]:
        path = output_dir / f"oral_argument_features_v1_plus_rich_side_{mode}.jsonl"
        rows = [merge_rows(row, rich_rows.get(row["case_id"]), mode=mode) for row in v1_rows]
        write_jsonl(path, rows)
        outputs[mode] = path
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Build additive v1 plus rich oral feature maps.")
    parser.add_argument("--v1-features", type=Path, required=True)
    parser.add_argument("--rich-features", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    outputs = build_maps(args.v1_features, args.rich_features, args.output_dir)
    print(json.dumps({name: str(path) for name, path in outputs.items()}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
