from __future__ import annotations

from dataclasses import dataclass

from scotus_sim.retrieval import Retriever
from scotus_sim.ollama_client import (
    DEFAULT_GENERATE_MODEL,
    DEFAULT_OLLAMA_URL,
    DEFAULT_TEMPERATURE,
    OllamaClient,
)


SIMULATION_WARNING = (
    "SIMULATED EDUCATIONAL OUTPUT: This is a research prototype grounded in retrieved public "
    "source material where available. It is not a prediction of any justice's actual vote."
)


@dataclass(slots=True)
class JusticeProfile:
    name: str
    slug: str
    philosophy_summary: str = "Pending corpus-grounded profile generation."
    interpretive_methods: list[str] | None = None
    key_issue_areas: list[str] | None = None
    representative_opinions: list[str] | None = None
    reasoning_patterns: list[str] | None = None
    limits_uncertainties: str = "Sparse or unindexed source coverage may limit fidelity."


class JusticeAgent:
    def __init__(
        self,
        profile: JusticeProfile,
        retriever: Retriever,
        ollama_url: str = DEFAULT_OLLAMA_URL,
        generation_model: str = DEFAULT_GENERATE_MODEL,
        generation_temperature: float = DEFAULT_TEMPERATURE,
        generation_seed: int | None = None,
        enable_generation: bool = True,
    ) -> None:
        self.profile = profile
        self.retriever = retriever
        self.client = OllamaClient(ollama_url)
        self.generation_model = generation_model
        self.generation_temperature = generation_temperature
        self.generation_seed = generation_seed
        self.enable_generation = enable_generation

    def retrieve(
        self,
        case_prompt: str,
        k: int = 5,
        cutoff_date: str | None = None,
        issue_tags: list[str] | None = None,
        diversify_documents: bool = True,
        max_chunks_per_document: int = 2,
    ) -> list[dict]:
        return self.retriever.search(
            self.profile.slug,
            case_prompt,
            k=k,
            cutoff_date=cutoff_date,
            issue_tags=issue_tags,
            diversify_documents=diversify_documents,
            max_chunks_per_document=max_chunks_per_document,
        )

    def initial_memo(self, case_prompt: str, retrieved: list[dict]) -> str:
        prompt = self._base_prompt(case_prompt, retrieved)
        prompt += """

Write an initial bench memo in this simulated justice-agent's voice and reasoning style.
Include:
- likely legal pressure points,
- questions or concerns,
- tentative disposition if supportable,
- source citations using the provided source numbers.
Keep uncertainty visible when sources are sparse.
Do not invent dates, docket numbers, procedural facts, clerk instructions, or source support.
If retrieved snippets are sparse, biographical, or not directly about the legal question, say so and
assign low confidence.
"""
        return self._generate_or_fallback(prompt, retrieved, "initial memo")

    def final_vote(self, case_prompt: str, retrieved: list[dict], peer_summary: str) -> str:
        prompt = self._base_prompt(case_prompt, retrieved)
        prompt += f"""

Other simulated justices' arguments, summarized:
{peer_summary}

Write a final simulated vote and reasoning. Start with one line:
VOTE: affirm|reverse|vacate|dismiss|other|uncertain

Then provide concise reasoning and cited source numbers. Include a confidence level.
Do not invent case facts, dates, procedural posture, or source support. If the retrieved sources do
not directly support the reasoning, explicitly separate prompt-provided precedent analysis from
justice-specific source grounding and assign low confidence.
"""
        return self._generate_or_fallback(prompt, retrieved, "final vote")

    def forced_choice_vote(
        self,
        case_prompt: str,
        retrieved: list[dict],
        vote_choices: list[str],
        side_labels: dict[str, str] | None = None,
    ) -> str:
        choices = "|".join(vote_choices)
        side_text = "\n".join(
            f"- {label}: {description}" for label, description in (side_labels or {}).items()
        )
        if not side_text:
            side_text = "No case-specific side labels provided."
        coalition_calibration = ""
        if set(vote_choices) == {"majority", "minority"}:
            coalition_calibration = """
Coalition-alignment calibration:
- This case uses majority/minority coalition labels, not merits-party labels.
- Treat majority as the default base-rate prediction for ordinary, unanimous, or lopsided cases.
- Choose minority only when the case prompt plus retrieved justice-specific sources give a concrete
  reason to expect this justice to dissent from the Court's disposition.
- Do not choose minority merely because the legal question is hard, because the profile mentions
  skepticism of a doctrine, or because the justice sometimes writes separately.
"""
        prompt = self._base_prompt(case_prompt, retrieved)
        prompt += f"""

Backtest task:
This is a historical evaluation. You are not claiming to know the real justice's vote. You are
making a simulated, source-grounded forced-choice prediction for measurement.

You must choose exactly one of these vote labels: {choices}

Case-specific vote meanings:
{side_text}

{coalition_calibration}

Start with exactly one line:
VOTE: {choices}

Then give 3-6 concise bullet points explaining the prediction. Cite source numbers where useful.
If evidence is weak, still choose the most likely label and state low confidence. Do not answer
uncertain unless uncertain is one of the allowed labels.
Do not infer the vote from which side sounds legally stronger in the case packet alone. Predict how
this justice-agent would likely align, giving special weight to temporally eligible writings by that
justice on the issue area.

"""
        return self._generate_or_fallback(prompt, retrieved, "forced-choice final vote")

    def two_stage_forced_choice_vote(
        self,
        case_prompt: str,
        retrieved: list[dict],
        vote_choices: list[str],
        side_labels: dict[str, str] | None = None,
    ) -> str:
        choices = "|".join(vote_choices)
        side_text = "\n".join(
            f"- {label}: {description}" for label, description in (side_labels or {}).items()
        )
        if not side_text:
            side_text = "No case-specific side labels provided."
        prompt = self._base_prompt(case_prompt, retrieved)
        prompt += f"""

Two-stage forced-choice backtest task:
This is a historical evaluation. You are making a simulated, source-grounded prediction for
measurement, not claiming to know the real justice's vote.

You must choose exactly one of these vote labels: {choices}

Case-specific vote meanings:
{side_text}

Process:
1. First assess the structured justice prior and any pre-decision case packet in the prompt.
2. Then assess the temporally eligible retrieved source snippets.
3. If the prior and retrieved sources conflict, explain which signal is more reliable and why.
4. Do not use post-decision knowledge or the historical majority/minority coalition.

Start with exactly one line:
VOTE: {choices}

Then provide:
- Prior signal.
- Retrieved-source signal.
- Final confidence.

"""
        return self._generate_or_fallback(prompt, retrieved, "two-stage forced-choice final vote")

    def _base_prompt(self, case_prompt: str, retrieved: list[dict]) -> str:
        sources = "\n\n".join(
            f"[{idx + 1}] {chunk['title']} ({chunk.get('citation') or 'uncited'}), "
            f"role={chunk.get('role')}, url={chunk.get('url')}\n"
            f"{chunk['text'][:900]}"
            for idx, chunk in enumerate(retrieved)
        )
        if not sources:
            sources = "No indexed sources were retrieved for this justice."
        methods = ", ".join(self.profile.interpretive_methods or ["pending"])
        issue_areas = ", ".join(self.profile.key_issue_areas or ["pending"])
        patterns = "\n".join(f"- {pattern}" for pattern in (self.profile.reasoning_patterns or []))
        if not patterns:
            patterns = "- Pending corpus-grounded reasoning pattern generation."
        return f"""
{SIMULATION_WARNING}

Justice-agent: {self.profile.name}
Profile summary: {self.profile.philosophy_summary}
Recurring interpretive methods: {methods}
Key issue areas: {issue_areas}
Reasoning patterns to test against the retrieved sources:
{patterns}
Known limits: {self.profile.limits_uncertainties}

Case prompt:
{case_prompt}

Retrieved source snippets:
{sources}

Source-grounding rule:
- Use only the retrieved source snippets and the user's prompt as support.
- Never imply a retrieved source says something it does not say.
- If snippets are only biographical or weakly relevant, the justice-specific confidence must be low.
- The profile is a hypothesis to test against the retrieved sources, not a source by itself.
"""

    def _generate_or_fallback(self, prompt: str, retrieved: list[dict], task_name: str) -> str:
        if not self.enable_generation:
            return self._extractive_fallback(retrieved, task_name, "generation disabled")
        try:
            text = self.client.generate(
                prompt,
                model=self.generation_model,
                temperature=self.generation_temperature,
                seed=self.generation_seed,
            )
        except Exception as exc:
            return self._extractive_fallback(retrieved, task_name, f"local generation failed ({exc})")
        return f"{SIMULATION_WARNING}\n\n{text}"

    def _extractive_fallback(self, retrieved: list[dict], task_name: str, reason: str) -> str:
        citations = "\n".join(
            f"- {chunk['title']} ({chunk.get('citation') or 'uncited'}): {chunk.get('url')}"
            for chunk in retrieved[:3]
        )
        if not citations:
            citations = "- No indexed source snippets available yet."
        vote_line = "VOTE: uncertain\n\n" if task_name == "final vote" else ""
        return (
            f"{SIMULATION_WARNING}\n\n"
            f"{vote_line}{self.profile.name} {task_name} extractive fallback: {reason}. "
            "The retrieval layer is present, but this response does not claim justice-specific "
            "reasoning beyond the sources listed below.\n\n"
            f"Top available sources:\n{citations}\n\n"
            "Confidence: low until the justice-specific corpus is expanded and indexed."
        )
