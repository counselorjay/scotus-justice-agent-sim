from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from scotus_sim.case_guidance import guidance_for_issue_tags


@dataclass(frozen=True)
class PromptModule:
    name: str
    description: str
    render: Callable[[dict, str | None], str]


def _as_lines(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list | tuple):
        return [str(item).strip() for item in value if str(item).strip()]
    text = str(value).strip()
    return [text] if text else []


def _format_mapping(value: object) -> list[str]:
    if not isinstance(value, dict):
        return []
    lines = []
    for key, item in value.items():
        item_text = str(item).strip()
        if item_text:
            lines.append(f"- {key}: {item_text}")
    return lines


def render_case_guidance(case: dict, justice_slug: str | None = None) -> str:
    del justice_slug
    guidance = guidance_for_issue_tags(case.get("issue_tags", []))
    if not guidance:
        return ""
    return f"Case-family guidance:\n{guidance}"


def render_side_mapping(case: dict, justice_slug: str | None = None) -> str:
    del justice_slug
    lines = _format_mapping(case.get("side_labels", {}))
    if not lines:
        return ""
    return "Side-mapping module:\n" + "\n".join(lines)


def render_case_characterization(case: dict, justice_slug: str | None = None) -> str:
    characterization = case.get("case_characterization", {})
    if not characterization:
        return ""
    if not isinstance(characterization, dict):
        raise TypeError(f"case_characterization must be an object for {case.get('case_id', 'unknown case')}")

    sections = []
    scalar_fields = [
        ("Primary doctrine", "primary_doctrine"),
        ("Procedural posture", "procedural_posture"),
        ("Decision axis", "decision_axis"),
        ("Likely vote hinge", "likely_vote_hinge"),
    ]
    for label, key in scalar_fields:
        values = _as_lines(characterization.get(key))
        if values:
            sections.append(f"{label}: {'; '.join(values)}")

    side_lines = _format_mapping(characterization.get("side_mapping"))
    if side_lines:
        sections.append("Side mapping:\n" + "\n".join(side_lines))

    list_fields = [
        ("Relevant frameworks", "relevant_frameworks"),
        ("Likely traps", "likely_traps"),
        ("Question framing cautions", "question_framing_cautions"),
    ]
    for label, key in list_fields:
        values = _as_lines(characterization.get(key))
        if values:
            sections.append(f"{label}:\n" + "\n".join(f"- {value}" for value in values))

    justice_notes = characterization.get("justice_notes", {})
    if justice_slug and isinstance(justice_notes, dict):
        notes = _as_lines(justice_notes.get(justice_slug))
        if notes:
            sections.append("Justice-specific characterization notes:\n" + "\n".join(f"- {note}" for note in notes))

    if not sections:
        return ""
    return "Case characterization module:\n" + "\n".join(sections)


_PROMPT_MODULES = {
    "case_guidance": PromptModule(
        name="case_guidance",
        description="Issue-family cautions derived from predeclared issue tags.",
        render=render_case_guidance,
    ),
    "case_characterization": PromptModule(
        name="case_characterization",
        description="Structured predecision doctrine, posture, side, and framing context from the case file.",
        render=render_case_characterization,
    ),
    "side_mapping": PromptModule(
        name="side_mapping",
        description="Explicit first-party and second-party vote meanings from the case file.",
        render=render_side_mapping,
    ),
}


def available_prompt_modules() -> dict[str, PromptModule]:
    return dict(_PROMPT_MODULES)


def render_prompt_modules(
    case: dict,
    module_names: list[str] | tuple[str, ...] | None,
    justice_slug: str | None = None,
) -> list[str]:
    rendered = []
    seen = set()
    unknown = []
    for raw_name in module_names or []:
        name = raw_name.strip()
        if not name or name in seen:
            continue
        module = _PROMPT_MODULES.get(name)
        if module is None:
            unknown.append(name)
            continue
        text = module.render(case, justice_slug)
        if text:
            rendered.append(text)
        seen.add(name)
    if unknown:
        available = ", ".join(sorted(_PROMPT_MODULES))
        raise ValueError(f"Unknown prompt module(s): {', '.join(unknown)}. Available modules: {available}")
    return rendered
