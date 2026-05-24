from __future__ import annotations

import json
from pathlib import Path

from build_v5_case_characterization_candidate import CASE_CHARACTERIZATIONS
from build_v5_side_posture_candidate import POSTURE_LABELS


BARRETT_CASE_ID = "barrett_v_united_states_2026"
EXTRA_ISSUE_TAGS = [
    "cumulative convictions",
    "double counting",
    "blockburger",
    "rule of lenity",
    "firearms offenses",
    "unit of prosecution",
]
ACTIVE_JUSTICES = {
    "john_roberts",
    "clarence_thomas",
    "samuel_alito",
    "elena_kagan",
    "brett_kavanaugh",
    "amy_coney_barrett",
}
ALL_JUSTICES = {
    "john_roberts",
    "clarence_thomas",
    "samuel_alito",
    "sonia_sotomayor",
    "elena_kagan",
    "neil_gorsuch",
    "brett_kavanaugh",
    "amy_coney_barrett",
    "ketanji_brown_jackson",
}


CONTEXT = (
    "Predecision Barrett cumulative-conviction context. first_party is Dwayne Barrett; "
    "second_party is the United States. The facts are violent and serious, but the "
    "legal question is narrow: whether one criminal act can support separate convictions "
    "under both statutory provisions. Do not let offense severity substitute for statutory "
    "analysis. A first_party path for Barrett is anti-double-counting/statutory-structure: "
    "when Congress creates overlapping firearm/homicide provisions, ask whether one offense "
    "is a lesser-included or predicate component of the other, whether the same unit of "
    "conduct is being counted twice, and whether clear-statement, merger, Blockburger, or "
    "lenity-adjacent principles cut against cumulative convictions for the same act. This "
    "path can appeal across ideological lines because it protects statutory limits and "
    "criminal charging boundaries without excusing the underlying conduct. A second_party "
    "path for the United States is separate-elements/prosecutorial-discretion: if each "
    "statute requires proof of an element the other does not, Congress may allow both "
    "convictions. Test whether the single-act framing and the relationship between the two "
    "provisions make cumulative conviction too much absent clear congressional authorization. "
    "Side mapping: first_party means the same single act cannot support both convictions; "
    "second_party means separate convictions under both provisions are allowed."
)


def main() -> None:
    source = Path("evaluation/cases_v5_merits_unseen.jsonl")
    output = Path("output/backtests/cases_v5_merits_barrett_cumulative_conviction_gate.jsonl")
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        case_id = row["case_id"]
        if case_id == BARRETT_CASE_ID:
            for tag in EXTRA_ISSUE_TAGS:
                if tag not in row.get("issue_tags", []):
                    row.setdefault("issue_tags", []).append(tag)
            row["justice_context"] = {justice: CONTEXT for justice in ACTIVE_JUSTICES}
        row["side_labels"] = POSTURE_LABELS.get(case_id, row.get("side_labels", {}))
        if case_id in CASE_CHARACTERIZATIONS:
            characterization = dict(CASE_CHARACTERIZATIONS[case_id])
            characterization["side_mapping"] = row["side_labels"]
            row["case_characterization"] = characterization
        if case_id == BARRETT_CASE_ID:
            row["prompt_modules"] = ["case_guidance", "case_characterization", "side_mapping"]
            row["prompt_module_exclusions"] = {
                justice: ["case_guidance", "case_characterization", "side_mapping"]
                for justice in sorted(ALL_JUSTICES - ACTIVE_JUSTICES)
            }
        else:
            row["prompt_modules"] = []
        row["notes"] = (
            row.get("notes", "")
            + " Candidate run tests cumulative-conviction guidance for the currently missed Barrett rows only."
        ).strip()
        rows.append(row)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows)
        + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(rows)} cases to {output}")


if __name__ == "__main__":
    main()
