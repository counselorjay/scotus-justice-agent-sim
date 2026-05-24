#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from scotus_sim.evaluation import read_jsonl, write_jsonl
from scotus_sim.profiles import get_profiles


JUSTICE_SCHOOL_WEIGHTS: dict[str, dict[str, int]] = {
    "john_roberts": {
        "textualism": 3,
        "originalism": 2,
        "precedent": 3,
        "institutionalism": 4,
        "minimalism": 4,
        "pragmatism": 2,
        "agency_skepticism": 3,
        "rights_expansion_caution": 3,
    },
    "clarence_thomas": {
        "textualism": 4,
        "originalism": 5,
        "precedent": 1,
        "institutionalism": 1,
        "minimalism": 1,
        "agency_skepticism": 5,
        "federalism": 4,
        "rights_expansion_caution": 3,
    },
    "samuel_alito": {
        "textualism": 4,
        "originalism": 4,
        "precedent": 2,
        "history_tradition": 5,
        "pragmatism": 3,
        "agency_skepticism": 4,
        "law_enforcement_deference": 4,
        "rights_expansion_caution": 5,
    },
    "sonia_sotomayor": {
        "textualism": 2,
        "precedent": 4,
        "pragmatism": 5,
        "purposivism": 4,
        "institutional_accountability": 5,
        "access_to_courts": 5,
        "criminal_defense_sensitivity": 5,
        "agency_deference": 4,
    },
    "elena_kagan": {
        "textualism": 4,
        "contextualism": 5,
        "precedent": 4,
        "purposivism": 4,
        "pragmatism": 4,
        "institutionalism": 3,
        "agency_deference": 4,
        "minimalism": 3,
    },
    "neil_gorsuch": {
        "textualism": 5,
        "originalism": 5,
        "precedent": 2,
        "formalism": 5,
        "agency_skepticism": 5,
        "individual_liberty": 4,
        "tribal_sovereignty": 5,
        "criminal_defense_sensitivity": 3,
    },
    "brett_kavanaugh": {
        "textualism": 4,
        "originalism": 3,
        "precedent": 4,
        "institutionalism": 4,
        "pragmatism": 3,
        "minimalism": 4,
        "agency_skepticism": 5,
        "separation_of_powers": 5,
    },
    "amy_coney_barrett": {
        "textualism": 5,
        "originalism": 5,
        "precedent": 3,
        "formalism": 4,
        "procedural_discipline": 5,
        "minimalism": 3,
        "history_tradition": 4,
        "rights_expansion_caution": 4,
    },
    "ketanji_brown_jackson": {
        "textualism": 4,
        "contextualism": 4,
        "precedent": 3,
        "purposivism": 4,
        "pragmatism": 4,
        "criminal_defense_sensitivity": 5,
        "civil_rights_sensitivity": 5,
        "access_to_courts": 4,
    },
}


ACTIVATION_PATTERNS: dict[str, list[str]] = {
    "textualism": [r"\btext\b", r"\bstatut", r"\bmeaning\b", r"\btitle\b", r"\bsection\b", r"\bu\.s\.c\b", r"\bact\b"],
    "contextualism": [r"\bcontext\b", r"\bscheme\b", r"\bstructure\b", r"\bstatutory\b"],
    "purposivism": [r"\bpurpose\b", r"\bcongress(?:ional)? intent\b", r"\bremedial\b"],
    "originalism": [r"\boriginal\b", r"\bfounding\b", r"\bhistory\b", r"\btradition\b", r"\bamendment\b"],
    "history_tradition": [r"\bhistory\b", r"\btradition\b", r"\bhistorical\b", r"\banalog"],
    "precedent": [r"\bprecedent\b", r"\boverrule\b", r"\bstare decisis\b", r"\bprior decision\b"],
    "minimalism": [r"\bnarrow\b", r"\bavoid(?:ance)?\b", r"\bprocedural\b", r"\bstanding\b", r"\bjurisdiction\b"],
    "institutionalism": [r"\bcourt\b", r"\bjudicial\b", r"\bseparation of powers\b", r"\barticle iii\b"],
    "agency_deference": [r"\bagency\b", r"\badministrative\b", r"\bdeference\b", r"\bregulation\b", r"\bepa\b", r"\bfcc\b", r"\bfda\b"],
    "agency_skepticism": [r"\bagency\b", r"\badministrative\b", r"\bmajor questions\b", r"\bdelegat", r"\bregulation\b"],
    "federalism": [r"\bfederalism\b", r"\bstate\b", r"\bsovereign\b", r"\btenth amendment\b"],
    "separation_of_powers": [r"\bseparation of powers\b", r"\barticle ii\b", r"\barticle iii\b", r"\bexecutive\b", r"\bcongress\b"],
    "formalism": [r"\belements?\b", r"\bcategorical\b", r"\bbright[- ]line\b", r"\bjurisdiction\b"],
    "procedural_discipline": [r"\bstanding\b", r"\bjurisdiction\b", r"\bparty\b", r"\bwaiver\b", r"\bforfeiture\b", r"\brecord\b"],
    "pragmatism": [r"\bpractical\b", r"\bconsequence\b", r"\bworkable\b", r"\badministrable\b"],
    "access_to_courts": [r"\bstanding\b", r"\baccess\b", r"\bremedy\b", r"\bjurisdiction\b", r"\bexhaustion\b"],
    "institutional_accountability": [r"\bofficer\b", r"\bpolice\b", r"\bagency\b", r"\baccountab", r"\bofficial\b"],
    "criminal_defense_sensitivity": [r"\bcriminal\b", r"\bconviction\b", r"\bsentence\b", r"\bdefendant\b", r"\bhabeas\b", r"\bjury\b"],
    "law_enforcement_deference": [r"\bcriminal\b", r"\bpolice\b", r"\bpublic safety\b", r"\bfirearm\b", r"\bprosecut"],
    "civil_rights_sensitivity": [r"\bcivil rights\b", r"\bequal protection\b", r"\bdiscrimination\b", r"\brace\b", r"\btitle vii\b"],
    "individual_liberty": [r"\bspeech\b", r"\breligion\b", r"\bsecond amendment\b", r"\bliberty\b", r"\bright\b"],
    "rights_expansion_caution": [r"\bright\b", r"\bdue process\b", r"\bequal protection\b", r"\bimplied\b"],
    "tribal_sovereignty": [r"\btribe\b", r"\btribal\b", r"\bindian\b"],
}


SCHOLARLY_TAXONOMY_SOURCES = [
    {
        "title": "Originalism Versus Living Constitutionalism: The Conceptual Structure of the Great Debate",
        "author": "Lawrence B. Solum",
        "url": "https://scholarship.law.georgetown.edu/facpub/2230/",
        "notes": "Used as a taxonomy anchor for originalism/living-constitutionalism distinctions.",
    },
    {
        "title": "The Supreme Court's Overruling of Constitutional Precedent",
        "author": "Congressional Research Service",
        "url": "https://www.congress.gov/crs-product/R45319",
        "notes": "Used as a taxonomy anchor for precedent and stare decisis features.",
    },
    {
        "title": "Academic Highlight: Which Textualism?",
        "author": "SCOTUSblog",
        "url": "https://www.scotusblog.com/2020/05/academic-highlight-which-textualism/",
        "notes": "Used as background for treating textualism as internally varied rather than one-dimensional.",
    },
]


def clean_text(value: object) -> str:
    return str(value or "").lower()


def case_blob(case: dict) -> str:
    fields = [
        case.get("case_name", ""),
        case.get("facts", ""),
        case.get("question", ""),
        case.get("legal_text", ""),
        case.get("precedents", ""),
        " ".join(str(tag) for tag in case.get("issue_tags", [])),
    ]
    return clean_text(" ".join(str(field) for field in fields))


def activated_methods(case: dict) -> dict[str, str]:
    text = case_blob(case)
    activations = {}
    for method, patterns in ACTIVATION_PATTERNS.items():
        hits = sum(1 for pattern in patterns if re.search(pattern, text))
        if hits >= 3:
            activations[method] = "high"
        elif hits >= 1:
            activations[method] = "medium"
    return activations


def weight_bucket(weight: int) -> str:
    if weight >= 5:
        return "very_high"
    if weight >= 4:
        return "high"
    if weight >= 3:
        return "medium"
    if weight >= 2:
        return "low"
    return "very_low"


def fit_bucket(weight: int, activation: str) -> str:
    activation_score = {"medium": 1, "high": 2}.get(activation, 0)
    score = weight * activation_score
    if score >= 8:
        return "strong"
    if score >= 5:
        return "moderate"
    if score >= 2:
        return "weak"
    return "none"


def load_deep_profile(profile_root: Path, slug: str) -> dict:
    path = profile_root / f"{slug}_profile.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def build_methodology_profiles(profile_root: Path) -> list[dict]:
    rows = []
    for profile in get_profiles():
        deep = load_deep_profile(profile_root, profile.slug)
        rows.append(
            {
                "justice": profile.name,
                "justice_slug": profile.slug,
                "feature_schema": "justice_methodology_profile_v1",
                "school_weights": JUSTICE_SCHOOL_WEIGHTS[profile.slug],
                "source_grounding": {
                    "existing_profile_summary": profile.philosophy_summary,
                    "deep_profile_summary": deep.get("judicial_philosophy_summary", ""),
                    "deep_profile_methods": deep.get("interpretive_methods", []),
                    "deep_profile_reasoning_patterns": deep.get("reasoning_patterns", [])[:12],
                    "representative_sources": deep.get("representative_sources", [])[:8],
                    "scholarly_taxonomy_sources": SCHOLARLY_TAXONOMY_SOURCES,
                },
                "limits": [
                    "School labels are research features, not claims that a justice votes mechanically.",
                    "Weights are hand-normalized from existing project profiles and should be audited against fuller corpora.",
                    "This module should be validated as a prediction feature before promotion.",
                ],
            }
        )
    return rows


def case_feature_row(case: dict) -> dict:
    activations = activated_methods(case)
    global_features = {f"juris_case_activates_{method}": level for method, level in sorted(activations.items())}
    global_features["juris_case_activation_count_bucket"] = (
        "many" if len(activations) >= 8 else "some" if len(activations) >= 4 else "few"
    )
    justice_features = {}
    for profile in get_profiles():
        weights = JUSTICE_SCHOOL_WEIGHTS[profile.slug]
        per_justice = {}
        top_fits = []
        for method, activation in sorted(activations.items()):
            if method not in weights:
                continue
            fit = fit_bucket(weights[method], activation)
            if fit == "none":
                continue
            per_justice[f"{method}_fit"] = fit
            per_justice[f"{method}_weight"] = weight_bucket(weights[method])
            if fit in {"strong", "moderate"}:
                top_fits.append(method)
        per_justice["strong_fit_count_bucket"] = (
            "many" if len(top_fits) >= 4 else "some" if len(top_fits) >= 2 else "few" if top_fits else "none"
        )
        if top_fits:
            per_justice["top_method_fit"] = top_fits[0]
        justice_features[profile.slug] = per_justice
    return {
        "case_id": case["case_id"],
        "case_name": case.get("case_name", ""),
        "feature_schema": "jurisprudential_lens_features_v1",
        "features": {**global_features, "_justice_features": justice_features},
        "notes": {
            "activated_methods": activations,
            "warning": "Educational/research simulation features only; not a claim to predict actual votes.",
        },
    }


def read_cases(paths: list[Path]) -> list[dict]:
    seen = set()
    cases = []
    for path in paths:
        for case in read_jsonl(path):
            if case["case_id"] in seen:
                continue
            seen.add(case["case_id"])
            cases.append(case)
    return cases


def main() -> None:
    parser = argparse.ArgumentParser(description="Build jurisprudential school-of-thought profile and case-fit features.")
    parser.add_argument("--cases", type=Path, action="append", required=True)
    parser.add_argument("--profile-root", type=Path, default=Path("output/deep_inference"))
    parser.add_argument("--profiles-output", type=Path, required=True)
    parser.add_argument("--features-output", type=Path, required=True)
    parser.add_argument("--audit-output", type=Path, required=True)
    args = parser.parse_args()

    profiles = build_methodology_profiles(args.profile_root)
    feature_rows = [case_feature_row(case) for case in read_cases(args.cases)]
    write_jsonl(args.profiles_output, profiles)
    write_jsonl(args.features_output, feature_rows)
    audit = {
        "feature_schema": "jurisprudential_lens_features_v1",
        "case_rows": len(feature_rows),
        "justice_profiles": len(profiles),
        "taxonomy_sources": SCHOLARLY_TAXONOMY_SOURCES,
    }
    args.audit_output.parent.mkdir(parents=True, exist_ok=True)
    args.audit_output.write_text(json.dumps(audit, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({"audit": str(args.audit_output), "features": str(args.features_output), "profiles": str(args.profiles_output), **audit}, indent=2))


if __name__ == "__main__":
    main()
