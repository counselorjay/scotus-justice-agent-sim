from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_predeclared_module_gate_candidate import GATED_CASE_MODULES
from build_v5_side_posture_candidate import POSTURE_LABELS


PROMPT_MODULE_EXCLUSIONS = {
    "berk_v_choy_2026": {
        "clarence_thomas": ["case_characterization", "side_mapping"],
    },
}


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_predeclared_module_gate_v2.jsonl")
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        case_id = row["case_id"]
        row["side_labels"] = POSTURE_LABELS.get(case_id, row.get("side_labels", {}))
        if case_id in CASE_CHARACTERIZATIONS:
            characterization = dict(CASE_CHARACTERIZATIONS[case_id])
            characterization["side_mapping"] = row["side_labels"]
            row["case_characterization"] = characterization
        row["prompt_modules"] = GATED_CASE_MODULES.get(case_id, [])
        if case_id in PROMPT_MODULE_EXCLUSIONS:
            row["prompt_module_exclusions"] = PROMPT_MODULE_EXCLUSIONS[case_id]
        row["notes"] = (
            row.get("notes", "")
            + " Candidate run adds prompt_modules plus justice-specific prompt_module_exclusions for a second module-gate experiment. Gate was derived from prior module-ablation analysis and is not an unseen result."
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
