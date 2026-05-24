from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from copy import copy
from pathlib import Path

from scotus_sim.cli import parse_vote
from scotus_sim.agent import JusticeAgent
from scotus_sim.justice_dates import cohort_label, parse_date, years_on_court
from scotus_sim.models import repo_path
from scotus_sim.ollama_client import DEFAULT_GENERATE_MODEL, DEFAULT_OLLAMA_URL, DEFAULT_TEMPERATURE
from scotus_sim.priors import justice_prior_context, read_prior_cases
from scotus_sim.profiles import get_profiles
from scotus_sim.prompt_modules import render_prompt_modules
from scotus_sim.retrieval import Retriever


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def append_jsonl(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def precedent_context_for_case(case: dict, precedent_context_root: Path | None = None) -> str:
    context_path = case.get("precedent_context_path", "")
    if not context_path:
        return ""
    path = Path(context_path)
    if not path.is_absolute():
        root = precedent_context_root or repo_path()
        path = root / path
    if not path.exists():
        raise FileNotFoundError(f"Precedent context not found for {case['case_id']}: {path}")
    return path.read_text(encoding="utf-8").strip()


def justice_context_for_case(case: dict, justice_slug: str | None = None) -> str:
    if justice_slug is None:
        return ""
    justice_context = case.get("justice_context", {})
    if not isinstance(justice_context, dict):
        raise TypeError(f"justice_context must be an object for {case['case_id']}")
    value = justice_context.get(justice_slug, "")
    if isinstance(value, list):
        return "\n".join(str(item) for item in value if str(item).strip())
    return str(value).strip()


def deep_profile_context(justice_slug: str | None, deep_profile_root: Path | None = None) -> str:
    if justice_slug is None or deep_profile_root is None:
        return ""
    path = deep_profile_root / f"{justice_slug}_profile.json"
    if not path.exists():
        return ""
    profile = json.loads(path.read_text(encoding="utf-8"))
    methods = "; ".join(profile.get("interpretive_methods", [])[:8])
    issue_areas = "; ".join(profile.get("key_issue_areas", [])[:8])
    patterns = "\n".join(f"- {item}" for item in profile.get("reasoning_patterns", [])[:8])
    cautions = "\n".join(f"- {item}" for item in profile.get("predictive_cautions", [])[:5])
    sources = []
    for source in profile.get("representative_sources", [])[:5]:
        if not isinstance(source, dict):
            continue
        title = source.get("title", "")
        role = source.get("role", "")
        why = source.get("why_it_matters", "")
        if title or why:
            sources.append(f"- {title} ({role}): {why}")
    source_text = "\n".join(sources)
    warning = profile.get("generation_warning", "")
    warning_text = f"\nDeep-profile generation warning: {warning}" if warning else ""
    return f"""
Deep inferred justice profile, generated from parsed source documents:
Summary: {profile.get("judicial_philosophy_summary", "")}
Methods: {methods}
Issue areas: {issue_areas}
Reasoning patterns:
{patterns or "- None extracted."}
Representative source anchors:
{source_text or "- None extracted."}
Cautions:
{cautions or "- None extracted."}{warning_text}
""".strip()


def case_prompt(
    case: dict,
    include_case_guidance: bool = False,
    prompt_modules: list[str] | None = None,
    precedent_context_root: Path | None = None,
    justice_slug: str | None = None,
    prior_context: str = "",
    deep_profile_root: Path | None = None,
) -> str:
    parts = [
        f"Case name:\n{case['case_name']}",
        f"Case facts:\n{case['facts']}",
        f"Legal question:\n{case['question']}",
        f"Relevant text:\n{case.get('legal_text') or 'Not provided.'}",
        f"Precedents:\n{case.get('precedents') or 'Not provided.'}",
        f"Lower court history:\n{case.get('lower_court_history') or 'Not provided.'}",
    ]
    precedent_context = precedent_context_for_case(case, precedent_context_root)
    if precedent_context:
        parts.append(f"Pre-decision precedent context:\n{precedent_context}")
    module_names = list(prompt_modules or [])
    if include_case_guidance and "case_guidance" not in module_names:
        module_names.insert(0, "case_guidance")
    parts.extend(render_prompt_modules(case, module_names, justice_slug))
    justice_context = justice_context_for_case(case, justice_slug)
    if justice_context:
        parts.append(f"Justice-specific pre-decision context:\n{justice_context}")
    if prior_context:
        parts.append(f"Justice-specific structured prior:\n{prior_context}")
    deep_context = deep_profile_context(justice_slug, deep_profile_root)
    if deep_context:
        parts.append(f"Justice-specific deep inferred profile:\n{deep_context}")
    return "\n\n".join(parts)


def existing_prediction_keys(path: Path) -> set[tuple[str, str]]:
    if not path.exists():
        return set()
    return {(row["case_id"], row["justice_slug"]) for row in read_jsonl(path)}


def select_case_rows(cases: list[dict], case_ids: set[str]) -> list[dict]:
    selected = [case for case in cases if case["case_id"] in case_ids]
    found = {case["case_id"] for case in selected}
    missing = sorted(case_ids - found)
    if missing:
        raise ValueError(f"Case ids not found: {', '.join(missing)}")
    return selected


def select_case_rows_with_prompt_modules(cases: list[dict]) -> list[dict]:
    return [case for case in cases if case_has_prompt_modules(case)]


def retrieval_policy_for_case(case: dict, args: argparse.Namespace) -> tuple[bool, int]:
    issue_tags = {tag.lower() for tag in case.get("issue_tags", [])}
    uncapped_tags = {tag.lower() for tag in getattr(args, "uncapped_issue_tag", [])}
    if issue_tags & uncapped_tags:
        return False, args.retrieval_max_chunks_per_document
    return args.diversify_documents, args.retrieval_max_chunks_per_document


def prompt_modules_for_case(case: dict, args: argparse.Namespace, justice_slug: str | None = None) -> list[str]:
    modules = list(getattr(args, "prompt_module", []) or [])
    if not getattr(args, "enable_case_prompt_modules", False):
        return modules
    case_modules = case.get("prompt_modules", [])
    if isinstance(case_modules, str):
        case_modules = [case_modules]
    if not isinstance(case_modules, list):
        raise TypeError(f"prompt_modules must be a string or list for {case['case_id']}")
    for module in case_modules:
        module_name = str(module).strip()
        if module_name and module_name not in modules:
            modules.append(module_name)
    exclusions = case.get("prompt_module_exclusions", {})
    excluded_modules = set()
    if isinstance(exclusions, list):
        excluded_modules.update(str(module).strip() for module in exclusions)
    elif isinstance(exclusions, dict):
        excluded_modules.update(str(module).strip() for module in exclusions.get("all", []))
        if justice_slug is not None:
            excluded_modules.update(str(module).strip() for module in exclusions.get(justice_slug, []))
    else:
        raise TypeError(f"prompt_module_exclusions must be an object or list for {case['case_id']}")
    return [module for module in modules if module not in excluded_modules]


def case_has_prompt_modules(case: dict) -> bool:
    modules = case.get("prompt_modules", [])
    return bool(modules)


def run_backtest(args: argparse.Namespace) -> list[dict]:
    cases = read_jsonl(args.cases)
    retriever = Retriever(index_root=args.index_root, ollama_url=args.ollama_url)
    prior_cases = read_prior_cases(args.prior_cases) if args.enable_justice_priors else []
    outputs = []
    existing = existing_prediction_keys(args.output) if args.resume else set()
    for case in cases:
        decision_date = case["decision_date"]
        as_of = parse_date(decision_date)
        if as_of is None:
            raise ValueError(f"Invalid decision_date for {case['case_id']}: {decision_date}")
        slugs = set(case.get("participating_justices") or [])
        profiles = get_profiles(slugs or None)
        diversify_documents, max_chunks_per_document = retrieval_policy_for_case(case, args)
        for profile in profiles:
            if (case["case_id"], profile.slug) in existing:
                continue
            cohort = cohort_label(profile.slug, as_of, cold_start_years=args.cold_start_years)
            if cohort == "not_seated" and not args.include_not_seated:
                continue
            active_prompt_modules = prompt_modules_for_case(case, args, profile.slug)
            if getattr(args, "only_active_case_prompt_modules", False) and not active_prompt_modules:
                continue
            prompt = case_prompt(
                case,
                include_case_guidance=args.enable_case_guidance,
                prompt_modules=active_prompt_modules,
                precedent_context_root=args.precedent_context_root,
                justice_slug=profile.slug,
                prior_context=(
                    justice_prior_context(
                        profile.slug,
                        case.get("issue_tags", []),
                        prior_cases,
                        limit=args.prior_limit,
                    )
                    if args.enable_justice_priors
                    else ""
                ),
                deep_profile_root=args.deep_profile_root,
            )
            agent = JusticeAgent(
                profile,
                retriever,
                ollama_url=args.ollama_url,
                generation_model=args.model,
                generation_temperature=args.temperature,
                generation_seed=args.seed,
                enable_generation=not args.no_generate,
            )
            retrieved = (
                []
                if args.skip_retrieval
                else agent.retrieve(
                    prompt,
                    k=args.k,
                    cutoff_date=decision_date,
                    issue_tags=case.get("issue_tags", []),
                    diversify_documents=diversify_documents,
                    max_chunks_per_document=max_chunks_per_document,
                )
            )
            vote_choices = case.get("vote_choices") or args.vote_choices.split(",")
            if args.no_generate:
                final = agent.final_vote(prompt, retrieved, "Backtest smoke run with generation disabled.")
            elif args.force_choice:
                if args.two_stage:
                    final = agent.two_stage_forced_choice_vote(
                        prompt,
                        retrieved,
                        vote_choices,
                        side_labels=case.get("side_labels", {}),
                    )
                else:
                    final = agent.forced_choice_vote(
                        prompt,
                        retrieved,
                        vote_choices,
                        side_labels=case.get("side_labels", {}),
                    )
            elif args.final_only:
                final = agent.final_vote(
                    prompt,
                    retrieved,
                    "No peer deliberation in this baseline run. Predict independently using only temporally eligible retrieved sources.",
                )
            else:
                memo = agent.initial_memo(prompt, retrieved)
                final = agent.final_vote(prompt, retrieved, memo)
            predicted_vote = parse_vote(final)
            actual_vote = (case.get("actual_votes") or {}).get(profile.slug, "unknown")
            output = {
                    "case_id": case["case_id"],
                    "case_name": case["case_name"],
                    "decision_date": decision_date,
                    "issue_tags": case.get("issue_tags", []),
                    "justice": profile.name,
                    "justice_slug": profile.slug,
                    "cohort": cohort,
                    "years_on_court": years_on_court(profile.slug, as_of),
                    "predicted_vote": predicted_vote,
                    "actual_vote": actual_vote,
                    "correct": predicted_vote == actual_vote,
                    "retrieved_count": len(retrieved),
                    "retrieved_sources": [
                        {
                            "title": hit["title"],
                            "date": hit.get("document_date", ""),
                            "role": hit.get("role", ""),
                            "score": hit.get("score", 0),
                            "url": hit.get("url", ""),
                        }
                        for hit in retrieved
                    ],
                    "response": final,
                }
            outputs.append(output)
            if args.checkpoint:
                append_jsonl(args.output, output)
                print(f"Wrote {case['case_id']} / {profile.slug}", flush=True)
    return outputs


def score_predictions(rows: list[dict]) -> dict:
    scored = [row for row in rows if row.get("actual_vote") not in {"", "unknown"}]
    by_cohort: dict[str, list[dict]] = defaultdict(list)
    by_justice: dict[str, list[dict]] = defaultdict(list)
    by_case: dict[str, list[dict]] = defaultdict(list)
    by_issue: dict[str, list[dict]] = defaultdict(list)
    for row in scored:
        by_cohort[row["cohort"]].append(row)
        by_justice[row["justice_slug"]].append(row)
        by_case[row["case_id"]].append(row)
        for issue in row.get("issue_tags", []):
            by_issue[issue].append(row)

    def summarize(group: list[dict]) -> dict:
        total = len(group)
        correct = sum(1 for row in group if row.get("correct"))
        return {"total": total, "correct": correct, "accuracy": correct / total if total else None}

    vote_confusion = Counter((row["actual_vote"], row["predicted_vote"]) for row in scored)
    return {
        "overall": summarize(scored),
        "by_case": {name: summarize(group) for name, group in sorted(by_case.items())},
        "by_cohort": {name: summarize(group) for name, group in sorted(by_cohort.items())},
        "by_issue": {name: summarize(group) for name, group in sorted(by_issue.items())},
        "by_justice": {name: summarize(group) for name, group in sorted(by_justice.items())},
        "vote_confusion": {f"{actual}->{predicted}": count for (actual, predicted), count in vote_confusion.items()},
    }


def compare_prediction_runs(baseline_rows: list[dict], candidate_rows: list[dict]) -> dict:
    baseline = {
        (row["case_id"], row["justice_slug"]): row
        for row in baseline_rows
        if row.get("actual_vote") not in {"", "unknown"}
    }
    candidate = {
        (row["case_id"], row["justice_slug"]): row
        for row in candidate_rows
        if row.get("actual_vote") not in {"", "unknown"}
    }
    shared_keys = sorted(set(baseline) & set(candidate))
    improved = []
    regressed = []
    changed = []
    for key in shared_keys:
        before = baseline[key]
        after = candidate[key]
        if before.get("predicted_vote") != after.get("predicted_vote"):
            changed.append(
                {
                    "case_id": key[0],
                    "justice_slug": key[1],
                    "actual_vote": after.get("actual_vote"),
                    "baseline_vote": before.get("predicted_vote"),
                    "candidate_vote": after.get("predicted_vote"),
                    "baseline_correct": before.get("correct"),
                    "candidate_correct": after.get("correct"),
                }
            )
        if not before.get("correct") and after.get("correct"):
            improved.append(changed[-1] if changed and changed[-1]["case_id"] == key[0] and changed[-1]["justice_slug"] == key[1] else {
                "case_id": key[0],
                "justice_slug": key[1],
                "actual_vote": after.get("actual_vote"),
                "baseline_vote": before.get("predicted_vote"),
                "candidate_vote": after.get("predicted_vote"),
            })
        elif before.get("correct") and not after.get("correct"):
            regressed.append(changed[-1] if changed and changed[-1]["case_id"] == key[0] and changed[-1]["justice_slug"] == key[1] else {
                "case_id": key[0],
                "justice_slug": key[1],
                "actual_vote": after.get("actual_vote"),
                "baseline_vote": before.get("predicted_vote"),
                "candidate_vote": after.get("predicted_vote"),
            })
    baseline_score = score_predictions([baseline[key] for key in shared_keys])
    candidate_score = score_predictions([candidate[key] for key in shared_keys])
    return {
        "shared_predictions": len(shared_keys),
        "baseline_overall": baseline_score["overall"],
        "candidate_overall": candidate_score["overall"],
        "delta_accuracy": (
            candidate_score["overall"]["accuracy"] - baseline_score["overall"]["accuracy"]
            if baseline_score["overall"]["accuracy"] is not None
            and candidate_score["overall"]["accuracy"] is not None
            else None
        ),
        "improved_count": len(improved),
        "regressed_count": len(regressed),
        "changed_vote_count": len(changed),
        "improved": improved,
        "regressed": regressed,
        "changed_votes": changed,
        "baseline_by_case": baseline_score["by_case"],
        "candidate_by_case": candidate_score["by_case"],
        "baseline_by_justice": baseline_score["by_justice"],
        "candidate_by_justice": candidate_score["by_justice"],
    }


def hydrate_prediction_rows(rows: list[dict], cases_path: Path | None) -> list[dict]:
    if cases_path is None:
        return rows
    cases = {case["case_id"]: case for case in read_jsonl(cases_path)}
    hydrated = []
    for row in rows:
        case = cases.get(row.get("case_id"), {})
        merged = dict(row)
        merged.setdefault("case_name", case.get("case_name", ""))
        merged.setdefault("decision_date", case.get("decision_date", ""))
        if not merged.get("issue_tags"):
            merged["issue_tags"] = case.get("issue_tags", [])
        hydrated.append(merged)
    return hydrated


def splice_prediction_runs(
    baseline_rows: list[dict],
    replacement_rows: list[dict],
    replacement_case_ids: set[str] | None = None,
    replacement_justice_slugs: set[str] | None = None,
    source_label: str = "replacement",
) -> list[dict]:
    replacements = {
        (row["case_id"], row["justice_slug"]): row
        for row in replacement_rows
        if replacement_case_ids is None or row["case_id"] in replacement_case_ids
        if replacement_justice_slugs is None or row["justice_slug"] in replacement_justice_slugs
    }
    spliced = []
    for row in baseline_rows:
        key = (row["case_id"], row["justice_slug"])
        if key in replacements:
            replacement = dict(replacements[key])
            replacement["splice_source"] = source_label
            spliced.append(replacement)
        else:
            baseline = dict(row)
            baseline.setdefault("splice_source", "baseline")
            spliced.append(baseline)
    return spliced


def resolve_policy_path(raw_path: str, policy_path: Path) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    policy_relative = policy_path.parent / path
    if policy_relative.exists():
        return policy_relative
    return repo_path(raw_path)


def apply_prediction_policy(baseline_rows: list[dict], policy: dict, policy_path: Path) -> tuple[list[dict], list[dict]]:
    rows = baseline_rows
    applied = []
    for intervention in policy.get("interventions", []):
        replacement_path = resolve_policy_path(intervention["replacement"], policy_path)
        case_ids = set(intervention.get("case_ids", [])) or None
        justice_slugs = set(intervention.get("justice_slugs", [])) or None
        source_label = intervention.get("name") or replacement_path.stem
        before_replacement_count = sum(1 for row in rows if row.get("splice_source") == source_label)
        rows = splice_prediction_runs(
            rows,
            read_jsonl(replacement_path),
            replacement_case_ids=case_ids,
            replacement_justice_slugs=justice_slugs,
            source_label=source_label,
        )
        after_replacement_count = sum(1 for row in rows if row.get("splice_source") == source_label)
        applied.append(
            {
                "name": source_label,
                "replacement": str(replacement_path),
                "case_ids": sorted(case_ids) if case_ids else "all",
                "justice_slugs": sorted(justice_slugs) if justice_slugs else "all",
                "replaced_rows": after_replacement_count - before_replacement_count,
            }
        )
    return rows, applied


def write_score(path: Path, rows: list[dict]) -> dict:
    score = score_predictions(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(score, indent=2, sort_keys=True), encoding="utf-8")
    return score


def write_comparison(path: Path, baseline_rows: list[dict], candidate_rows: list[dict]) -> dict:
    comparison = compare_prediction_runs(baseline_rows, candidate_rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(comparison, indent=2, sort_keys=True), encoding="utf-8")
    return comparison


def run_selective_ablation(args: argparse.Namespace) -> dict:
    selected_cases = select_case_rows(read_jsonl(args.cases), set(args.case_id))
    write_jsonl(args.selected_cases_output, selected_cases)

    run_args = copy(args)
    run_args.cases = args.selected_cases_output
    run_args.output = args.predictions_output
    if args.checkpoint and not args.resume and args.predictions_output.exists():
        args.predictions_output.unlink()
    generated_rows = run_backtest(run_args)
    if not args.checkpoint:
        write_jsonl(args.predictions_output, generated_rows)

    targeted_rows = hydrate_prediction_rows(read_jsonl(args.predictions_output), args.cases)
    targeted_score = write_score(args.targeted_score_output, targeted_rows)

    baseline_rows = hydrate_prediction_rows(read_jsonl(args.baseline), args.cases)
    spliced_rows = splice_prediction_runs(
        baseline_rows,
        targeted_rows,
        {case["case_id"] for case in selected_cases},
    )
    write_jsonl(args.spliced_output, spliced_rows)
    spliced_score = write_score(args.spliced_score_output, spliced_rows)
    comparison = write_comparison(args.comparison_output, baseline_rows, spliced_rows)
    return {
        "selected_cases": len(selected_cases),
        "targeted_predictions": len(targeted_rows),
        "targeted_score": targeted_score["overall"],
        "spliced_score": spliced_score["overall"],
        "comparison": {
            "improved_count": comparison["improved_count"],
            "regressed_count": comparison["regressed_count"],
            "changed_vote_count": comparison["changed_vote_count"],
            "delta_accuracy": comparison["delta_accuracy"],
        },
    }


def run_module_gate_ablation(args: argparse.Namespace) -> dict:
    selected_cases = select_case_rows_with_prompt_modules(read_jsonl(args.cases))
    if not selected_cases:
        raise ValueError("No cases with prompt_modules found.")
    write_jsonl(args.selected_cases_output, selected_cases)

    run_args = copy(args)
    run_args.cases = args.selected_cases_output
    run_args.output = args.predictions_output
    run_args.enable_case_prompt_modules = True
    run_args.only_active_case_prompt_modules = True
    if args.checkpoint and not args.resume and args.predictions_output.exists():
        args.predictions_output.unlink()
    generated_rows = run_backtest(run_args)
    if not args.checkpoint:
        write_jsonl(args.predictions_output, generated_rows)

    targeted_rows = hydrate_prediction_rows(read_jsonl(args.predictions_output), args.cases)
    targeted_score = write_score(args.targeted_score_output, targeted_rows)

    baseline_rows = hydrate_prediction_rows(read_jsonl(args.baseline), args.cases)
    spliced_rows = splice_prediction_runs(
        baseline_rows,
        targeted_rows,
        {case["case_id"] for case in selected_cases},
        source_label=args.source_label,
    )
    write_jsonl(args.spliced_output, spliced_rows)
    spliced_score = write_score(args.spliced_score_output, spliced_rows)
    comparison = write_comparison(args.comparison_output, baseline_rows, spliced_rows)
    return {
        "selected_cases": len(selected_cases),
        "targeted_predictions": len(targeted_rows),
        "targeted_score": targeted_score["overall"],
        "spliced_score": spliced_score["overall"],
        "comparison": {
            "improved_count": comparison["improved_count"],
            "regressed_count": comparison["regressed_count"],
            "changed_vote_count": comparison["changed_vote_count"],
            "delta_accuracy": comparison["delta_accuracy"],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run or score SCOTUS backtests with temporal cutoffs.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--cases", type=Path, default=repo_path("evaluation", "cases.sample.jsonl"))
    run_parser.add_argument("--output", type=Path, default=repo_path("output", "backtests", "predictions_v0.jsonl"))
    run_parser.add_argument("--index-root", type=Path, default=repo_path("data", "indexes"))
    run_parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL)
    run_parser.add_argument("--model", default=DEFAULT_GENERATE_MODEL)
    run_parser.add_argument(
        "--temperature",
        type=float,
        default=None,
        help="Ollama generation temperature. Defaults to SCOTUS_TEMPERATURE or the project default.",
    )
    run_parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional Ollama generation seed for lower-variance backtests.",
    )
    run_parser.add_argument("--no-generate", action="store_true")
    run_parser.add_argument("--force-choice", action="store_true")
    run_parser.add_argument("--vote-choices", default="affirm,reverse")
    run_parser.add_argument(
        "--final-only",
        action="store_true",
        help="Use one generated final-vote call per justice instead of memo plus final-vote calls.",
    )
    run_parser.add_argument("--include-not-seated", action="store_true")
    run_parser.add_argument("--cold-start-years", type=float, default=3.0)
    run_parser.add_argument("--checkpoint", action="store_true", help="Append each prediction as it completes.")
    run_parser.add_argument("--resume", action="store_true", help="Skip predictions already present in output.")
    run_parser.add_argument(
        "--no-diversify-documents",
        action="store_false",
        dest="diversify_documents",
        help="Use raw score order instead of capping repeated chunks from the same document.",
    )
    run_parser.set_defaults(diversify_documents=True)
    run_parser.add_argument(
        "--retrieval-max-chunks-per-document",
        type=int,
        default=2,
        help="Maximum chunks to return from one source document when document diversification is enabled.",
    )
    run_parser.add_argument(
        "--uncapped-issue-tag",
        action="append",
        default=[],
        help="Issue tag for which retrieval should use raw score order. May be repeated.",
    )
    run_parser.add_argument(
        "--enable-case-guidance",
        action="store_true",
        help="Add experimental issue-family guidance to the case prompt. Alias for --prompt-module case_guidance.",
    )
    run_parser.add_argument(
        "--prompt-module",
        action="append",
        default=[],
        help=(
            "Enable a named prompt module. May be repeated. "
            "Current modules: case_guidance, case_characterization, side_mapping."
        ),
    )
    run_parser.add_argument(
        "--enable-case-prompt-modules",
        action="store_true",
        help="Also enable modules listed in each case row's prompt_modules field.",
    )
    run_parser.add_argument(
        "--enable-justice-priors",
        action="store_true",
        help="Add structured justice prior examples from a predeclared training case file.",
    )
    run_parser.add_argument("--prior-cases", type=Path, default=repo_path("evaluation", "cases_v2.jsonl"))
    run_parser.add_argument("--prior-limit", type=int, default=6)
    run_parser.add_argument(
        "--two-stage",
        action="store_true",
        help="For forced-choice runs, ask for prior assessment before retrieval assessment.",
    )
    run_parser.add_argument(
        "--precedent-context-root",
        type=Path,
        default=repo_path(),
        help="Root directory used to resolve optional precedent_context_path fields in case files.",
    )
    run_parser.add_argument("-k", type=int, default=5)
    run_parser.add_argument(
        "--skip-retrieval",
        action="store_true",
        help="Skip vector retrieval and test generation from case packet, guidance, and priors only.",
    )
    run_parser.add_argument(
        "--deep-profile-root",
        type=Path,
        default=None,
        help="Optional directory of *_profile.json deep inference profiles to inject per justice.",
    )

    score_parser = subparsers.add_parser("score")
    score_parser.add_argument("--predictions", type=Path, default=repo_path("output", "backtests", "predictions_v0.jsonl"))
    score_parser.add_argument("--cases", type=Path, default=None, help="Optional case file used to hydrate issue tags in older prediction files.")
    score_parser.add_argument("--output", type=Path, default=repo_path("output", "backtests", "score_v0.json"))

    compare_parser = subparsers.add_parser("compare")
    compare_parser.add_argument("--baseline", type=Path, required=True)
    compare_parser.add_argument("--candidate", type=Path, required=True)
    compare_parser.add_argument("--cases", type=Path, default=None, help="Optional case file used to hydrate issue tags in older prediction files.")
    compare_parser.add_argument("--output", type=Path, default=repo_path("output", "backtests", "compare.json"))

    splice_parser = subparsers.add_parser("splice")
    splice_parser.add_argument("--baseline", type=Path, required=True)
    splice_parser.add_argument("--replacement", type=Path, required=True)
    splice_parser.add_argument(
        "--case-id",
        action="append",
        default=[],
        help="Limit replacement rows to a case id. May be repeated. Defaults to all replacement rows.",
    )
    splice_parser.add_argument(
        "--justice-slug",
        action="append",
        default=[],
        help="Limit replacement rows to a justice slug. May be repeated. Defaults to all replacement rows.",
    )
    splice_parser.add_argument(
        "--source-label",
        default="replacement",
        help="Label assigned to rows replaced by this splice.",
    )
    splice_parser.add_argument("--output", type=Path, required=True)

    policy_splice_parser = subparsers.add_parser("policy-splice")
    policy_splice_parser.add_argument("--baseline", type=Path, required=True)
    policy_splice_parser.add_argument("--policy", type=Path, required=True)
    policy_splice_parser.add_argument("--output", type=Path, required=True)
    policy_splice_parser.add_argument("--cases", type=Path, default=None)
    policy_splice_parser.add_argument("--score-output", type=Path, default=None)
    policy_splice_parser.add_argument("--comparison-output", type=Path, default=None)

    selective_parser = subparsers.add_parser("selective")
    selective_parser.add_argument("--cases", type=Path, required=True)
    selective_parser.add_argument("--case-id", action="append", required=True)
    selective_parser.add_argument("--baseline", type=Path, required=True)
    selective_parser.add_argument("--selected-cases-output", type=Path, required=True)
    selective_parser.add_argument("--predictions-output", type=Path, required=True)
    selective_parser.add_argument("--targeted-score-output", type=Path, required=True)
    selective_parser.add_argument("--spliced-output", type=Path, required=True)
    selective_parser.add_argument("--spliced-score-output", type=Path, required=True)
    selective_parser.add_argument("--comparison-output", type=Path, required=True)
    selective_parser.add_argument("--index-root", type=Path, default=repo_path("data", "indexes"))
    selective_parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL)
    selective_parser.add_argument("--model", default=DEFAULT_GENERATE_MODEL)
    selective_parser.add_argument("--temperature", type=float, default=None)
    selective_parser.add_argument("--seed", type=int, default=None)
    selective_parser.add_argument("--no-generate", action="store_true")
    selective_parser.add_argument("--force-choice", action="store_true")
    selective_parser.add_argument("--vote-choices", default="affirm,reverse")
    selective_parser.add_argument("--final-only", action="store_true")
    selective_parser.add_argument("--include-not-seated", action="store_true")
    selective_parser.add_argument("--cold-start-years", type=float, default=3.0)
    selective_parser.add_argument("--checkpoint", action="store_true")
    selective_parser.add_argument("--resume", action="store_true")
    selective_parser.add_argument("--no-diversify-documents", action="store_false", dest="diversify_documents")
    selective_parser.set_defaults(diversify_documents=True)
    selective_parser.add_argument("--retrieval-max-chunks-per-document", type=int, default=2)
    selective_parser.add_argument("--uncapped-issue-tag", action="append", default=[])
    selective_parser.add_argument("--enable-case-guidance", action="store_true")
    selective_parser.add_argument(
        "--prompt-module",
        action="append",
        default=[],
        help=(
            "Enable a named prompt module. May be repeated. "
            "Current modules: case_guidance, case_characterization, side_mapping."
        ),
    )
    selective_parser.add_argument(
        "--enable-case-prompt-modules",
        action="store_true",
        help="Also enable modules listed in each case row's prompt_modules field.",
    )
    selective_parser.add_argument("--enable-justice-priors", action="store_true")
    selective_parser.add_argument("--prior-cases", type=Path, default=repo_path("evaluation", "cases_v2.jsonl"))
    selective_parser.add_argument("--prior-limit", type=int, default=6)
    selective_parser.add_argument("--two-stage", action="store_true")
    selective_parser.add_argument("--precedent-context-root", type=Path, default=repo_path())
    selective_parser.add_argument("-k", type=int, default=5)
    selective_parser.add_argument("--skip-retrieval", action="store_true")
    selective_parser.add_argument("--deep-profile-root", type=Path, default=None)

    module_gate_parser = subparsers.add_parser("module-gate")
    module_gate_parser.add_argument("--cases", type=Path, required=True)
    module_gate_parser.add_argument("--baseline", type=Path, required=True)
    module_gate_parser.add_argument("--selected-cases-output", type=Path, required=True)
    module_gate_parser.add_argument("--predictions-output", type=Path, required=True)
    module_gate_parser.add_argument("--targeted-score-output", type=Path, required=True)
    module_gate_parser.add_argument("--spliced-output", type=Path, required=True)
    module_gate_parser.add_argument("--spliced-score-output", type=Path, required=True)
    module_gate_parser.add_argument("--comparison-output", type=Path, required=True)
    module_gate_parser.add_argument("--source-label", default="case_prompt_module_gate")
    module_gate_parser.add_argument("--index-root", type=Path, default=repo_path("data", "indexes"))
    module_gate_parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL)
    module_gate_parser.add_argument("--model", default=DEFAULT_GENERATE_MODEL)
    module_gate_parser.add_argument("--temperature", type=float, default=None)
    module_gate_parser.add_argument("--seed", type=int, default=None)
    module_gate_parser.add_argument("--no-generate", action="store_true")
    module_gate_parser.add_argument("--force-choice", action="store_true")
    module_gate_parser.add_argument("--vote-choices", default="affirm,reverse")
    module_gate_parser.add_argument("--final-only", action="store_true")
    module_gate_parser.add_argument("--include-not-seated", action="store_true")
    module_gate_parser.add_argument("--cold-start-years", type=float, default=3.0)
    module_gate_parser.add_argument("--checkpoint", action="store_true")
    module_gate_parser.add_argument("--resume", action="store_true")
    module_gate_parser.add_argument("--no-diversify-documents", action="store_false", dest="diversify_documents")
    module_gate_parser.set_defaults(diversify_documents=True)
    module_gate_parser.add_argument("--retrieval-max-chunks-per-document", type=int, default=2)
    module_gate_parser.add_argument("--uncapped-issue-tag", action="append", default=[])
    module_gate_parser.add_argument("--enable-case-guidance", action="store_true")
    module_gate_parser.add_argument("--prompt-module", action="append", default=[])
    module_gate_parser.add_argument("--enable-case-prompt-modules", action="store_true", default=True)
    module_gate_parser.add_argument("--only-active-case-prompt-modules", action="store_true", default=True)
    module_gate_parser.add_argument("--enable-justice-priors", action="store_true")
    module_gate_parser.add_argument("--prior-cases", type=Path, default=repo_path("evaluation", "cases_v2.jsonl"))
    module_gate_parser.add_argument("--prior-limit", type=int, default=6)
    module_gate_parser.add_argument("--two-stage", action="store_true")
    module_gate_parser.add_argument("--precedent-context-root", type=Path, default=repo_path())
    module_gate_parser.add_argument("-k", type=int, default=5)
    module_gate_parser.add_argument("--skip-retrieval", action="store_true")
    module_gate_parser.add_argument("--deep-profile-root", type=Path, default=None)

    args = parser.parse_args()
    if args.command in {"run", "selective", "module-gate"} and args.temperature is None:
        args.temperature = DEFAULT_TEMPERATURE
    if args.command == "run":
        if args.checkpoint and not args.resume and args.output.exists():
            args.output.unlink()
        rows = run_backtest(args)
        if not args.checkpoint:
            write_jsonl(args.output, rows)
        print(f"Wrote {len(rows)} predictions to {args.output}")
    elif args.command == "score":
        rows = hydrate_prediction_rows(read_jsonl(args.predictions), args.cases)
        score = write_score(args.output, rows)
        print(json.dumps(score, indent=2, sort_keys=True))
    elif args.command == "compare":
        baseline_rows = hydrate_prediction_rows(read_jsonl(args.baseline), args.cases)
        candidate_rows = hydrate_prediction_rows(read_jsonl(args.candidate), args.cases)
        comparison = write_comparison(args.output, baseline_rows, candidate_rows)
        print(json.dumps(comparison, indent=2, sort_keys=True))
    elif args.command == "splice":
        replacement_case_ids = set(args.case_id) if args.case_id else None
        replacement_justice_slugs = set(args.justice_slug) if args.justice_slug else None
        baseline_rows = read_jsonl(args.baseline)
        replacement_rows = read_jsonl(args.replacement)
        replacement_keys = {
            (row["case_id"], row["justice_slug"])
            for row in replacement_rows
            if replacement_case_ids is None or row["case_id"] in replacement_case_ids
            if replacement_justice_slugs is None or row["justice_slug"] in replacement_justice_slugs
        }
        baseline_keys = {(row["case_id"], row["justice_slug"]) for row in baseline_rows}
        rows = splice_prediction_runs(
            baseline_rows,
            replacement_rows,
            replacement_case_ids,
            replacement_justice_slugs,
            source_label=args.source_label,
        )
        write_jsonl(args.output, rows)
        replacement_count = len(replacement_keys & baseline_keys)
        print(f"Wrote {len(rows)} spliced predictions to {args.output}; replaced {replacement_count} rows")
    elif args.command == "policy-splice":
        policy = json.loads(args.policy.read_text(encoding="utf-8"))
        baseline_rows = hydrate_prediction_rows(read_jsonl(args.baseline), args.cases)
        rows, applied = apply_prediction_policy(baseline_rows, policy, args.policy)
        write_jsonl(args.output, rows)
        summary = {"policy_id": policy.get("id", args.policy.stem), "predictions": len(rows), "applied": applied}
        if args.score_output:
            score = write_score(args.score_output, hydrate_prediction_rows(rows, args.cases))
            summary["score"] = score["overall"]
        if args.comparison_output:
            comparison = write_comparison(args.comparison_output, baseline_rows, rows)
            summary["comparison"] = {
                "improved_count": comparison["improved_count"],
                "regressed_count": comparison["regressed_count"],
                "changed_vote_count": comparison["changed_vote_count"],
                "delta_accuracy": comparison["delta_accuracy"],
            }
        print(json.dumps(summary, indent=2, sort_keys=True))
    elif args.command == "selective":
        summary = run_selective_ablation(args)
        print(json.dumps(summary, indent=2, sort_keys=True))
    elif args.command == "module-gate":
        summary = run_module_gate_ablation(args)
        print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
