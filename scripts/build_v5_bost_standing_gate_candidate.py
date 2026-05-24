from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


EXTRA_ISSUE_TAGS = {
    "bost_v_illinois_state_board_of_elections_2026": ["standing", "candidate standing"],
}


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_bost_standing_gate.jsonl")
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        case_id = row["case_id"]
        for tag in EXTRA_ISSUE_TAGS.get(case_id, []):
            if tag not in row.get("issue_tags", []):
                row.setdefault("issue_tags", []).append(tag)
        row["side_labels"] = POSTURE_LABELS.get(case_id, row.get("side_labels", {}))
        if case_id in CASE_CHARACTERIZATIONS:
            characterization = dict(CASE_CHARACTERIZATIONS[case_id])
            characterization["side_mapping"] = row["side_labels"]
            row["case_characterization"] = characterization
        row["prompt_modules"] = ["case_guidance", "side_mapping"] if case_id in EXTRA_ISSUE_TAGS else []
        row["notes"] = (
            row.get("notes", "")
            + " Candidate run tests candidate-election-standing guidance for Bost only, to be spliced into the current cached gate baseline."
        ).strip()
        rows.append(row)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(rows)} cases to {output}")


if __name__ == "__main__":
    main()
