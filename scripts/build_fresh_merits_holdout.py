from __future__ import annotations

import argparse
import html
import json
import re
import urllib.request
from datetime import datetime
from pathlib import Path


JUSTICE_SLUGS = {
    "Roberts": "john_roberts",
    "Thomas": "clarence_thomas",
    "Alito": "samuel_alito",
    "Sotomayor": "sonia_sotomayor",
    "Kagan": "elena_kagan",
    "Gorsuch": "neil_gorsuch",
    "Kavanaugh": "brett_kavanaugh",
    "Barrett": "amy_coney_barrett",
    "Jackson": "ketanji_brown_jackson",
}

DEFAULT_EXCLUDE_CASE_FILES = [
    Path("evaluation/cases_v2.jsonl"),
    Path("evaluation/cases_v4_merits_holdout.jsonl"),
]


def compact(value: object) -> str:
    text = re.sub(r"<[^>]+>", " ", str(value or ""))
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def slugify(value: str) -> str:
    text = compact(value).lower()
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
    return text[:80]


def fetch_json(url: str) -> object:
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.load(response)


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def excluded_case_names(paths: list[Path]) -> set[str]:
    names = set()
    for path in paths:
        for row in read_jsonl(path):
            if row.get("case_name"):
                names.add(row["case_name"])
    return names


def decided_date(source: dict) -> str:
    for event in source.get("timeline") or []:
        if event.get("event") == "Decided" and event.get("dates"):
            return datetime.fromtimestamp(event["dates"][0]).date().isoformat()
    return ""


def tokens(value: str) -> set[str]:
    stopwords = {
        "america",
        "attorney",
        "company",
        "corp",
        "corporation",
        "department",
        "general",
        "inc",
        "llc",
        "ltd",
        "state",
        "states",
        "the",
        "united",
    }
    return {
        token
        for token in re.sub(r"[^a-z0-9]+", " ", compact(value).lower()).split()
        if len(token) > 2 and token not in stopwords
    }


def acronym(value: str) -> str:
    return "".join(word[0] for word in re.findall(r"[A-Z][A-Za-z]*", compact(value)))


def side_for_winner(winner: str, first_party: str, second_party: str) -> str:
    winner_norm = compact(winner).lower()
    first_norm = compact(first_party).lower()
    second_norm = compact(second_party).lower()
    if winner_norm and (winner_norm in first_norm or first_norm in winner_norm):
        return "first_party"
    if winner_norm and (winner_norm in second_norm or second_norm in winner_norm):
        return "second_party"
    winner_tokens = tokens(winner)
    first_tokens = tokens(first_party)
    second_tokens = tokens(second_party)
    if winner_tokens and winner_tokens <= first_tokens:
        return "first_party"
    if winner_tokens and winner_tokens <= second_tokens:
        return "second_party"
    winner_acronym = re.sub(r"[^A-Z]", "", compact(winner))
    if winner_acronym and len(winner_acronym) >= 3:
        if winner_acronym == acronym(first_party):
            return "first_party"
        if winner_acronym == acronym(second_party):
            return "second_party"
    raise ValueError(
        f"Cannot map winning_party={winner!r} to first={first_party!r} or second={second_party!r}"
    )


def issue_tags(source: dict, detail: dict, holdout_tag: str = "unseen-v5") -> list[str]:
    text = " ".join(
        [
            compact(source.get("question")),
            compact(source.get("description")),
            compact(detail.get("facts_of_the_case")),
            compact(detail.get("question")),
        ]
    ).lower()
    tags = ["holdout", holdout_tag, "oyez-derived"]
    rules = [
        ("administrative law", ["agency", "administrative", "apa", "federal election commission"]),
        ("civil procedure", ["jurisdiction", "removal", "venue", "procedure"]),
        ("constitutional law", ["first amendment", "fourth amendment", "fifth amendment", "constitution"]),
        ("criminal law", ["criminal", "habeas", "sentence", "prisoner", "conviction"]),
        ("elections", ["election", "campaign"]),
        ("immigration", ["immigration", "asylum", "removal"]),
        ("intellectual property", ["copyright", "trademark", "patent"]),
        ("labor employment", ["employee", "pension", "erisa"]),
        ("religion", ["religion", "rluipa", "religious"]),
        ("statutory interpretation", ["statute", "statutory", "section", "§"]),
        ("torts", ["tort", "liability", "damages"]),
    ]
    for tag, needles in rules:
        if any(needle in text for needle in needles):
            tags.append(tag)
    return list(dict.fromkeys(tags))


def lower_court_history(detail: dict) -> str:
    history = detail.get("lower_court") or detail.get("lower_court_decision")
    return compact(history) if history else "Not provided."


def packet_text(case: dict, detail: dict) -> str:
    return "\n".join(
        [
            f"# Pre-Decision Case Packet: {case['case_name']}",
            "",
            "This packet is built from Oyez case metadata and excludes the Supreme Court's merits",
            "holding, vote breakdown, and opinion reasoning.",
            "",
            f"- Docket: {case.get('docket_number', '')}",
            f"- Decision date: {case['decision_date']}",
            f"- First party label: {detail.get('first_party', '')}",
            f"- Second party label: {detail.get('second_party', '')}",
            f"- Oyez source: {detail.get('href', '')}",
            f"- Justia source: {detail.get('justia_url', '')}",
            "",
            "## Facts",
            case["facts"],
            "",
            "## Question Presented",
            case["question"],
            "",
            "## Lower Court History",
            case.get("lower_court_history", "Not provided."),
            "",
            "## Relevant Text",
            case.get("legal_text", "Not provided."),
            "",
            "## Precedent Notes",
            case.get("precedents", "Not provided."),
        ]
    )


def build_case(source: dict, detail: dict, holdout_tag: str = "unseen-v5") -> dict | None:
    decisions = detail.get("decisions") or []
    if not decisions:
        return None
    decision = decisions[0]
    first_party = compact(detail.get("first_party"))
    second_party = compact(detail.get("second_party"))
    winner_side = side_for_winner(compact(decision.get("winning_party")), first_party, second_party)
    loser_side = "second_party" if winner_side == "first_party" else "first_party"
    actual_votes = {}
    for vote in decision.get("votes") or []:
        slug = JUSTICE_SLUGS.get((vote.get("member") or {}).get("last_name"))
        if slug:
            actual_votes[slug] = winner_side if vote.get("vote") == "majority" else loser_side
    if sorted(actual_votes) != sorted(JUSTICE_SLUGS.values()):
        return None

    case_name = compact(source.get("name") or detail.get("name"))
    decision_date = decided_date(source)
    if not case_name or not decision_date:
        return None
    case_id = f"{slugify(case_name)}_{decision_date[:4]}"
    case = {
        "actual_outcome": winner_side,
        "actual_votes": actual_votes,
        "case_id": case_id,
        "case_name": case_name,
        "decision_date": decision_date,
        "docket_number": compact(source.get("docket_number") or detail.get("docket_number")),
        "facts": compact(detail.get("facts_of_the_case") or source.get("description")),
        "issue_tags": issue_tags(source, detail, holdout_tag=holdout_tag),
        "legal_text": "Held-out Oyez seed does not separately extract constitutional or statutory text; use the legal question and cited source link.",
        "lower_court_history": lower_court_history(detail),
        "merits_label_source": "Oyez winning_party mapped to first_party/second_party before prediction run",
        "notes": (
            "Fresh merits-side benchmark generated from Oyez metadata before model predictions; "
            "actual votes map each justice's majority/minority alignment onto the winning or losing merits side."
        ),
        "participating_justices": list(JUSTICE_SLUGS.values()),
        "precedents": "Not provided in this held-out seed. Future high-quality evals should add pre-decision precedent packets without post-decision leakage.",
        "question": compact(detail.get("question") or source.get("question")),
        "side_labels": {"first_party": first_party, "second_party": second_party},
        "source_url": detail.get("href") or source.get("href"),
        "vote_choices": ["first_party", "second_party"],
    }
    return case


def vote_counts(case: dict) -> tuple[int, int]:
    votes = list((case.get("actual_votes") or {}).values())
    return votes.count("first_party"), votes.count("second_party")


def balance_score(cases: list[dict]) -> tuple[float, float, int]:
    first_votes = 0
    second_votes = 0
    outcome_counts = {"first_party": 0, "second_party": 0}
    unanimous_count = 0
    for case in cases:
        first, second = vote_counts(case)
        first_votes += first
        second_votes += second
        outcome = case.get("actual_outcome")
        if outcome in outcome_counts:
            outcome_counts[outcome] += 1
        if first == 0 or second == 0:
            unanimous_count += 1
    vote_total = first_votes + second_votes
    vote_imbalance = abs((first_votes / vote_total) - 0.5) if vote_total else 1.0
    outcome_total = outcome_counts["first_party"] + outcome_counts["second_party"]
    outcome_imbalance = (
        abs((outcome_counts["first_party"] / outcome_total) - 0.5) if outcome_total else 1.0
    )
    return vote_imbalance, outcome_imbalance, unanimous_count


def select_balanced_cases(candidates: list[dict], max_cases: int, beam_width: int = 64) -> list[dict]:
    beams_by_size: dict[int, list[tuple[tuple[int, ...], list[dict]]]] = {0: [((), [])]}
    for index, candidate in enumerate(candidates):
        next_beams = {size: list(beams) for size, beams in beams_by_size.items()}
        for size, beams in beams_by_size.items():
            if size >= max_cases:
                continue
            target_size = size + 1
            next_beams.setdefault(target_size, [])
            for selected_indexes, selected_cases in beams:
                next_beams[target_size].append(((*selected_indexes, index), [*selected_cases, candidate]))
        for size, beams in next_beams.items():
            beams.sort(key=lambda item: (balance_score(item[1]), item[0]))
            next_beams[size] = beams[:beam_width]
        beams_by_size = next_beams
    complete = beams_by_size.get(max_cases, [])
    if not complete:
        largest_size = max(beams_by_size)
        return beams_by_size[largest_size][0][1]
    return min(complete, key=lambda item: (balance_score(item[1]), item[0]))[1]


def write_packet(case: dict, detail: dict, packets_root: Path) -> None:
    packet_path = packets_root / f"{case['case_id']}.md"
    packet_path.write_text(packet_text(case, detail), encoding="utf-8")
    case["precedent_context_path"] = str(packet_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a fresh Oyez-derived merits-side holdout file.")
    parser.add_argument("--term", action="append", default=None, help="Oyez term to include. May repeat.")
    parser.add_argument("--max-cases", type=int, default=12)
    parser.add_argument("--output", type=Path, default=Path("evaluation/cases_v5_merits_unseen.jsonl"))
    parser.add_argument("--manifest-output", type=Path, default=Path("output/holdout_v5_oyez_sources.json"))
    parser.add_argument("--packets-root", type=Path, default=Path("evaluation/predecision_packets_v5"))
    parser.add_argument("--exclude-case-file", action="append", type=Path, default=DEFAULT_EXCLUDE_CASE_FILES)
    parser.add_argument(
        "--selection-mode",
        choices=["first", "balanced"],
        default="first",
        help="Use first valid cases or greedily choose a more vote/outcome-balanced split.",
    )
    parser.add_argument(
        "--candidate-pool",
        type=int,
        default=48,
        help="Maximum valid candidates to collect before balanced selection.",
    )
    parser.add_argument(
        "--holdout-tag",
        default="unseen-v5",
        help="Issue tag to attach to generated cases, such as unseen-v8.",
    )
    args = parser.parse_args()

    terms = args.term or ["2025"]
    exclude_names = excluded_case_names(args.exclude_case_file)
    args.packets_root.mkdir(parents=True, exist_ok=True)
    rows = []
    seen_case_ids = set()
    candidates = []
    candidate_details = {}
    manifest = []
    skipped = []
    for term in terms:
        sources = fetch_json(f"https://api.oyez.org/cases?filter=term:{term}&per_page=100")
        for source in sources:
            enough_first = args.selection_mode == "first" and len(rows) >= args.max_cases
            enough_balanced = args.selection_mode == "balanced" and len(candidates) >= args.candidate_pool
            if enough_first or enough_balanced:
                break
            name = compact(source.get("name"))
            if name in exclude_names:
                skipped.append({"name": name, "reason": "excluded_prior_case"})
                continue
            if not decided_date(source):
                skipped.append({"name": name, "reason": "not_decided"})
                continue
            try:
                detail = fetch_json(source["href"])
                case = build_case(source, detail, holdout_tag=args.holdout_tag)
            except Exception as exc:
                skipped.append({"name": name, "reason": f"error: {exc}"})
                continue
            if case is None:
                skipped.append({"name": name, "reason": "incomplete_or_unmappable_votes"})
                continue
            if case["case_id"] in seen_case_ids:
                skipped.append({"name": name, "reason": "duplicate_case_id"})
                continue
            seen_case_ids.add(case["case_id"])
            if args.selection_mode == "first":
                write_packet(case, detail, args.packets_root)
                rows.append(case)
            else:
                candidates.append(case)
                candidate_details[case["case_id"]] = detail
            manifest.append(
                {
                    "case_id": case["case_id"],
                    "name": name,
                    "href": source.get("href"),
                    "decision_date": case["decision_date"],
                    "docket_number": case.get("docket_number", ""),
                    "justia_url": detail.get("justia_url", ""),
                }
            )
        enough_first = args.selection_mode == "first" and len(rows) >= args.max_cases
        enough_balanced = args.selection_mode == "balanced" and len(candidates) >= args.candidate_pool
        if enough_first or enough_balanced:
            break

    if args.selection_mode == "balanced":
        rows = select_balanced_cases(candidates, args.max_cases)
        selected_ids = {case["case_id"] for case in rows}
        for case in rows:
            write_packet(case, candidate_details[case["case_id"]], args.packets_root)
        for case in candidates:
            if case["case_id"] not in selected_ids:
                skipped.append({"name": case["case_name"], "reason": "balanced_selection_not_selected"})
        manifest = [row for row in manifest if row["case_id"] in selected_ids]

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )
    args.manifest_output.parent.mkdir(parents=True, exist_ok=True)
    args.manifest_output.write_text(
        json.dumps(
            {
                "candidate_pool": args.candidate_pool,
                "cases": manifest,
                "holdout_tag": args.holdout_tag,
                "selection_mode": args.selection_mode,
                "skipped": skipped,
            },
            indent=2,
            sort_keys=True,
        ),
        encoding="utf-8",
    )
    print(f"Wrote {len(rows)} cases to {args.output}")
    print(f"Wrote manifest to {args.manifest_output}")
    print(f"Wrote packets to {args.packets_root}")


if __name__ == "__main__":
    main()
