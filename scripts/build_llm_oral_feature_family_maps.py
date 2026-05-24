#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, write_jsonl


FAMILIES = {
    "confidence_only": ["llm_oral_confidence"],
    "pressure_only": ["llm_oral_apparent_pressure_side", "llm_oral_apparent_coalition_pressure"],
    "skepticism_only": ["llm_oral_petitioner_skepticism", "llm_oral_respondent_skepticism"],
    "concessions_only": ["llm_oral_petitioner_concessions", "llm_oral_respondent_concessions"],
    "limiting_principle_only": [
        "llm_oral_petitioner_limiting_principle_trouble",
        "llm_oral_respondent_limiting_principle_trouble",
    ],
    "side_specific_all": [
        "llm_oral_petitioner_skepticism",
        "llm_oral_respondent_skepticism",
        "llm_oral_petitioner_concessions",
        "llm_oral_respondent_concessions",
        "llm_oral_petitioner_limiting_principle_trouble",
        "llm_oral_respondent_limiting_principle_trouble",
    ],
}


def family_rows(rows: list[dict], family: str, keys: list[str]) -> list[dict]:
    output = []
    for row in rows:
        features = row.get("features", {})
        output.append(
            {
                **row,
                "feature_schema": f"{row.get('feature_schema', 'llm_oral')}_{family}",
                "features": {key: features[key] for key in keys if key in features},
            }
        )
    return output


def build_family_maps(input_path: Path, output_dir: Path) -> dict:
    rows = read_jsonl(input_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = {}
    for family, keys in FAMILIES.items():
        path = output_dir / f"llm_oral_{family}.jsonl"
        write_jsonl(path, family_rows(rows, family, keys))
        outputs[family] = str(path)
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Build LLM oral feature-family ablation maps.")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    print(json.dumps(build_family_maps(args.input, args.output_dir), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
