from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    justices = json.loads((ROOT / "config" / "justices.json").read_text(encoding="utf-8"))
    for justice in justices:
        slug = justice["slug"]
        for folder in ["raw", "processed", "indexes"]:
            path = ROOT / "data" / folder / slug
            path.mkdir(parents=True, exist_ok=True)
            keep = path / ".gitkeep"
            if not keep.exists():
                keep.write_text("", encoding="utf-8")
    print(f"Created data folders for {len(justices)} justices.")


if __name__ == "__main__":
    main()

