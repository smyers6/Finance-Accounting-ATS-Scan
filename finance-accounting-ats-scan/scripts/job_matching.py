"""Transparent job-description coverage analysis; not a hiring prediction."""
from __future__ import annotations

import re
from typing import Any

from resume_intelligence import find_skill_evidence, load_aliases

SECTION_HEADINGS = {
    "required": (
        "minimum qualifications", "basic qualifications", "required qualifications",
        "required skills", "requirements", "what you need", "what we're looking for",
        "qualifications",
    ),
    "preferred": (
        "preferred qualifications", "preferred skills", "nice to have",
        "additional qualifications", "bonus qualifications",
    ),
    "responsibilities": (
        "responsibilities", "what you'll do", "what you will do", "the role",
        "job responsibilities", "key responsibilities",
    ),
}


def _heading_kind(line: str) -> str | None:
    value = re.sub(r"[^a-z0-9]+", " ", line.lower()).strip().rstrip(":")
    for kind, headings in SECTION_HEADINGS.items():
        if value in headings:
            return kind
    return None


def _classify_line(line: str, section: str) -> str:
    lower = line.lower()
    if any(term in lower for term in ("preferred", "nice to have", "bonus", "ideally")):
        return "preferred"
    if any(term in lower for term in ("required", "must have", "minimum qualification", "must be")):
        return "required"
    return section if section in {"required", "preferred", "responsibilities"} else "unclassified"


def extract_job_requirements(job_text: str) -> dict[str, Any]:
    if not isinstance(job_text, str) or not job_text.strip():
        raise ValueError("Job description is empty.")
    aliases = load_aliases()
    categories: dict[str, set[str]] = {
        "required": set(), "preferred": set(), "responsibilities": set(), "unclassified": set()
    }
    section = "unclassified"
    title = next((line.strip() for line in job_text.splitlines() if line.strip()), None)
    for raw in job_text.splitlines():
        line = raw.strip().lstrip("•●▪◦*- ").strip()
        if not line:
            continue
        heading = _heading_kind(line)
        if heading:
            section = heading
            continue
        kind = _classify_line(line, section)
        for skill_id, terms in aliases.items():
            if any(re.search(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", line, re.I) for term in terms):
                categories[kind].add(skill_id)
    return {
        "job_title_guess": title,
        "skills_by_category": {key: sorted(values) for key, values in categories.items()},
        "counts": {key: len(values) for key, values in categories.items()},
        "extraction_note": "Only terms in the maintained skill-alias dictionary are extracted. Review the original posting for degree, graduation, location, experience, and other requirements."
    }


def match_resume_to_job(resume_text: str, job_text: str) -> dict[str, Any]:
    requirements = extract_job_requirements(job_text)
    evidence = find_skill_evidence(resume_text)
    aliases = load_aliases()
    result: dict[str, Any] = {}
    for category in ("required", "preferred", "responsibilities", "unclassified"):
        entries = []
        for skill_id in requirements["skills_by_category"][category]:
            hits = evidence.get(skill_id, [])
            entries.append({
                "skill_id": skill_id,
                "skill_name": skill_id.replace("-", " ").title(),
                "demonstrated_in_resume": bool(hits),
                "resume_evidence": hits[:3],
                "recognized_aliases": aliases.get(skill_id, []),
            })
        result[category] = {
            "total": len(entries),
            "demonstrated": sum(1 for item in entries if item["demonstrated_in_resume"]),
            "not_demonstrated": [item["skill_id"] for item in entries if not item["demonstrated_in_resume"]],
            "items": entries,
        }
    req_total = result["required"]["total"]
    pref_total = result["preferred"]["total"]
    req_rate = result["required"]["demonstrated"] / req_total if req_total else None
    pref_rate = result["preferred"]["demonstrated"] / pref_total if pref_total else None
    if req_rate is not None and pref_rate is not None:
        alignment = round((0.75 * req_rate + 0.25 * pref_rate) * 100, 1)
        formula = "75% required-skill coverage + 25% preferred-skill coverage"
    elif req_rate is not None:
        alignment = round(req_rate * 100, 1)
        formula = "required-skill coverage; no preferred skills were identified"
    elif pref_rate is not None:
        alignment = round(pref_rate * 100, 1)
        formula = "preferred-skill coverage only; no required skills were identified"
    else:
        alignment = None
        formula = "not calculated because no classifiable skills were identified"
    return {
        "schema_version": "2.0.0-dev.1",
        "analysis_scope": "deterministic_skill_coverage",
        "job_title_guess": requirements["job_title_guess"],
        "alignment_score": alignment,
        "score_meaning": "Percentage coverage of recognized skill terms in this supplied resume, not an interview probability, hiring prediction, eligibility decision, or proprietary ATS score.",
        "calculation": formula,
        "required_coverage": None if req_rate is None else round(req_rate * 100, 1),
        "preferred_coverage": None if pref_rate is None else round(pref_rate * 100, 1),
        "requirements": result,
        "eligibility": {
            "status": "not_assessed",
            "reason": "Degree, graduation date, location, work authorization, and other eligibility requirements require explicit structured review."
        },
        "limitations": [
            "Only skills represented in the maintained alias dictionary are matched.",
            "A missing match means not demonstrated in the supplied resume, not necessarily unqualified.",
            "Synonym matching is lexical and does not establish proficiency or context.",
            "Review the full job posting before making an application decision."
        ],
    }
