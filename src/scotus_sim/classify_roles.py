from __future__ import annotations

import argparse
import re
from pathlib import Path

from scotus_sim.io_utils import read_jsonl, write_jsonl
from scotus_sim.models import repo_path

JUSTICE_PATTERNS = {
    "john_roberts": r"ROBERTS,\s*C\.\s*J\.",
    "clarence_thomas": r"THOMAS,\s*J\.",
    "samuel_alito": r"ALITO,\s*J\.",
    "sonia_sotomayor": r"SOTOMAYOR,\s*J\.",
    "elena_kagan": r"KAGAN,\s*J\.",
    "neil_gorsuch": r"GORSUCH,\s*J\.",
    "brett_kavanaugh": r"KAVANAUGH,\s*J\.",
    "amy_coney_barrett": r"BARRETT,\s*J\.",
    "ketanji_brown_jackson": r"JACKSON,\s*J\.",
}


def classify_text_role(justice_slug: str, text: str) -> str | None:
    name_pattern = JUSTICE_PATTERNS.get(justice_slug)
    if not name_pattern:
        return None
    window = text[:25000]
    if re.search(name_pattern + r".{0,220}dissent", window, flags=re.IGNORECASE | re.DOTALL):
        return "dissent"
    if re.search(name_pattern + r".{0,220}concurr", window, flags=re.IGNORECASE | re.DOTALL):
        return "concurrence"
    if re.search(
        name_pattern + r".{0,220}(delivered|announced).{0,120}opinion",
        window,
        flags=re.IGNORECASE | re.DOTALL,
    ):
        return "majority"
    return None


def classify_metadata_file(metadata_path: Path) -> int:
    rows = read_jsonl(metadata_path)
    changed = 0
    for row in rows:
        if row.get("role") != "other":
            continue
        text_path = row.get("text_path")
        if not text_path:
            continue
        path = repo_path(text_path)
        if not path.exists():
            continue
        role = classify_text_role(row["justice_slug"], path.read_text(encoding="utf-8", errors="ignore"))
        if role:
            row["role"] = role
            row["notes"] = (row.get("notes", "") + f" Role auto-classified as {role} from extracted text.").strip()
            changed += 1
    write_jsonl(metadata_path, rows)
    return changed


def main() -> None:
    parser = argparse.ArgumentParser(description="Classify obvious majority/concurrence/dissent roles.")
    parser.add_argument("--metadata-dir", type=Path, default=repo_path("data", "metadata"))
    parser.add_argument("--justice", action="append")
    args = parser.parse_args()
    paths = (
        [args.metadata_dir / f"{justice}.jsonl" for justice in args.justice]
        if args.justice
        else sorted(args.metadata_dir.glob("*.jsonl"))
    )
    for path in paths:
        print(f"{path.name}: classified {classify_metadata_file(path)} roles")


if __name__ == "__main__":
    main()
