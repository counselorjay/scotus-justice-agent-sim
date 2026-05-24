from __future__ import annotations

import argparse
import re
from pathlib import Path

from scotus_sim.agent import JusticeAgent, SIMULATION_WARNING
from scotus_sim.ollama_client import DEFAULT_GENERATE_MODEL, DEFAULT_OLLAMA_URL
from scotus_sim.profiles import get_profiles
from scotus_sim.retrieval import Retriever


def build_case_prompt(args: argparse.Namespace) -> str:
    parts = [
        f"Case facts:\n{args.facts}",
        f"Legal question:\n{args.question}",
        f"Relevant text:\n{args.legal_text or 'Not provided.'}",
        f"Precedents:\n{args.precedents or 'Not provided.'}",
        f"Lower court history:\n{args.lower_court_history or 'Not provided.'}",
    ]
    return "\n\n".join(parts)


def parse_vote(text: str) -> str:
    match = re.search(r"^VOTE:\s*([a-zA-Z_ -]+)", text, flags=re.MULTILINE)
    if not match:
        return "uncertain"
    return match.group(1).strip().lower()


def summarize_peer_memos(memos: dict[str, str], max_chars: int = 900) -> str:
    summaries = []
    for name, memo in memos.items():
        compact = " ".join(memo.split())
        summaries.append(f"{name}: {compact[:max_chars]}")
    return "\n".join(summaries)


def draft_opinion_summary(votes: dict[str, str], finals: dict[str, str]) -> str:
    buckets: dict[str, list[str]] = {}
    for justice, vote in votes.items():
        buckets.setdefault(vote, []).append(justice)
    sorted_buckets = sorted(buckets.items(), key=lambda item: len(item[1]), reverse=True)
    if not sorted_buckets:
        return "No votes produced."
    lead_vote, majority = sorted_buckets[0]
    minority = [name for vote, names in sorted_buckets[1:] for name in names]
    return (
        f"Simulated leading disposition: {lead_vote} ({len(majority)} justice-agents)\n"
        f"Possible majority bloc: {', '.join(majority)}\n"
        f"Possible separate/dissenting bloc: {', '.join(minority) if minority else 'None'}\n\n"
        "Opinion summary drafting is intentionally conservative in this scaffold. Review the "
        "justice-by-justice final reasoning and cited snippets before treating any bloc summary "
        "as meaningful."
    )


def run(args: argparse.Namespace) -> str:
    case_prompt = build_case_prompt(args)
    slugs = set(args.justices.split(",")) if args.justices else None
    profiles = get_profiles(slugs)
    retriever = Retriever(index_root=args.index_root, ollama_url=args.ollama_url)
    agents = [
        JusticeAgent(
            profile,
            retriever,
            ollama_url=args.ollama_url,
            generation_model=args.model,
            enable_generation=not args.no_generate,
        )
        for profile in profiles
    ]

    retrieved_by_justice = {}
    memos = {}
    for agent in agents:
        issue_tags = [tag.strip() for tag in args.issue_tags.split(",") if tag.strip()]
        retrieved = agent.retrieve(
            case_prompt,
            k=args.k,
            cutoff_date=args.cutoff_date,
            issue_tags=issue_tags,
        )
        retrieved_by_justice[agent.profile.name] = retrieved
        memos[agent.profile.name] = agent.initial_memo(case_prompt, retrieved)

    peer_summary = summarize_peer_memos(memos)
    finals = {}
    votes = {}
    for agent in agents:
        final = agent.final_vote(case_prompt, retrieved_by_justice[agent.profile.name], peer_summary)
        finals[agent.profile.name] = final
        votes[agent.profile.name] = parse_vote(final)

    lines = [f"# SCOTUS Agent Simulation\n\n{SIMULATION_WARNING}\n"]
    lines.append("## Vote Table\n")
    lines.append("| Justice-agent | Simulated vote |")
    lines.append("|---|---|")
    for name, vote in votes.items():
        lines.append(f"| {name} | {vote} |")

    lines.append("\n## Justice-by-Justice Initial Reasoning\n")
    for name, memo in memos.items():
        lines.append(f"### {name}\n{memo}\n")

    lines.append("\n## Justice-by-Justice Final Reasoning\n")
    for name, final in finals.items():
        lines.append(f"### {name}\n{final}\n")

    lines.append("\n## Cited Source Snippets\n")
    for name, chunks in retrieved_by_justice.items():
        lines.append(f"### {name}")
        if not chunks:
            lines.append("No indexed snippets retrieved.")
        for idx, chunk in enumerate(chunks, start=1):
            snippet = " ".join(chunk["text"].split())[:500]
            lines.append(
                f"- [{idx}] {chunk['title']} ({chunk.get('citation') or 'uncited'}), "
                f"score={chunk.get('score', 0):.3f}, {chunk.get('url')}\n  {snippet}"
            )

    lines.append("\n## Simulated Opinion Summary\n")
    lines.append(draft_opinion_summary(votes, finals))
    lines.append("\n## Confidence\n")
    lines.append(
        "Low until the corpus contains substantial justice-specific writings and the retrieved "
        "sources are reviewed. Confidence should be reported per justice based on coverage."
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a local SCOTUS justice-agent simulation.")
    parser.add_argument("--facts", required=True)
    parser.add_argument("--question", required=True)
    parser.add_argument("--legal-text", default="")
    parser.add_argument("--precedents", default="")
    parser.add_argument("--lower-court-history", default="")
    parser.add_argument("--cutoff-date", help="Only retrieve documents dated before this YYYY-MM-DD date.")
    parser.add_argument("--issue-tags", default="", help="Comma-separated issue tags for retrieval reranking.")
    parser.add_argument("--justices", help="Comma-separated justice slugs for a smaller smoke test.")
    parser.add_argument("--index-root", type=Path, default=Path("data/indexes"))
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL)
    parser.add_argument("--model", default=DEFAULT_GENERATE_MODEL)
    parser.add_argument(
        "--no-generate",
        action="store_true",
        help="Skip LLM drafting and produce extractive retrieval-only output for fast smoke tests.",
    )
    parser.add_argument("-k", type=int, default=5)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = run(args)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
