"""Deterministic, local resume text diagnostics. No network or AI calls."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ALIASES_PATH = ROOT / "references" / "skill-aliases.json"

HEADING_ALIASES = {
    "summary": {"summary", "professional summary", "profile", "objective", "career objective"},
    "education": {"education", "academic background", "academic history"},
    "experience": {"experience", "work experience", "professional experience", "employment", "employment history"},
    "projects": {"projects", "technical projects", "academic projects", "selected projects"},
    "skills": {"skills", "technical skills", "core skills", "competencies", "technical competencies"},
    "certifications": {"certifications", "licenses", "licenses and certifications"},
    "leadership": {"leadership", "leadership experience", "activities", "extracurricular activities", "volunteer experience"},
    "awards": {"awards", "honors", "honours", "awards and honors"},
}
BULLET_RE = re.compile(r"^\s*(?:[•●▪◦‣*-]|\d+[.)])\s+")
METRIC_RE = re.compile(
    r"(?:\$\s*)?\b\d[\d,]*(?:\.\d+)?\s*(?:%|percent|×|x|K|M|B|hours?|days?|weeks?|months?|years?)?\b",
    re.IGNORECASE,
)
DATE_RE = re.compile(r"\b(?:19|20)\d{2}\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(?:19|20)\d{2}\b", re.I)
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
PHONE_RE = re.compile(r"(?<!\w)(?:\+?1[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)\d{3}[\s.-]?\d{4}(?!\w)")
URL_VALUE_RE = re.compile(r"(?:https?://|www\.)\S+", re.I)
LINKEDIN_URL_RE = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/\S+", re.I)

ACTION_VERBS = {
    "analyzed", "automated", "built", "calculated", "created", "developed", "designed",
    "evaluated", "executed", "implemented", "improved", "increased", "led", "managed",
    "prepared", "reconciled", "reduced", "reviewed", "streamlined", "tested", "trained",
    "validated", "coordinated", "generated", "forecasted", "modeled", "modelled",
}
WEAK_PHRASES = ("responsible for", "duties included", "helped with", "worked on", "assisted with")


def load_aliases() -> dict[str, list[str]]:
    return json.loads(ALIASES_PATH.read_text(encoding="utf-8"))


def redact_contact_values(text: str) -> str:
    """Mask direct contact details before excerpts or bullet text are returned."""
    value = EMAIL_RE.sub("[email redacted]", text)
    value = PHONE_RE.sub("[phone redacted]", value)
    value = LINKEDIN_URL_RE.sub("[profile URL redacted]", value)
    return URL_VALUE_RE.sub("[URL redacted]", value)


def normalize_heading(line: str) -> str:
    value = line.strip().rstrip(":").strip()
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def extract_sections(text: str) -> dict[str, list[tuple[int, str]]]:
    """Return recognized section lines with original 1-based line numbers."""
    sections: dict[str, list[tuple[int, str]]] = {key: [] for key in HEADING_ALIASES}
    sections["unclassified"] = []
    heading_lookup = {
        normalize_heading(alias): key
        for key, aliases in HEADING_ALIASES.items()
        for alias in aliases
    }
    current = "unclassified"
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        normalized = normalize_heading(line)
        if len(line) <= 64 and normalized in heading_lookup:
            current = heading_lookup[normalized]
            continue
        sections[current].append((number, line))
    return sections


def _term_pattern(term: str) -> re.Pattern[str]:
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", re.I)


def find_skill_evidence(text: str, aliases: dict[str, list[str]] | None = None) -> dict[str, list[dict[str, Any]]]:
    aliases = aliases or load_aliases()
    lines = text.splitlines()
    evidence: dict[str, list[dict[str, Any]]] = {}
    for skill_id, terms in aliases.items():
        hits = []
        for line_number, line in enumerate(lines, start=1):
            matched = next((term for term in terms if _term_pattern(term).search(line)), None)
            if matched:
                hits.append({"line": line_number, "matched_term": matched, "excerpt": redact_contact_values(line.strip())[:240]})
        if hits:
            evidence[skill_id] = hits
    return evidence


def analyze_resume_text(text: str) -> dict[str, Any]:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Resume text is empty.")
    lines = text.splitlines()
    sections = extract_sections(text)
    found_sections = [name for name, values in sections.items() if name != "unclassified" and values]
    bullets = [
        {"line": number, "text": redact_contact_values(line.strip())}
        for number, line in enumerate(lines, start=1)
        if BULLET_RE.match(line)
    ]
    metric_bullets = [item for item in bullets if METRIC_RE.search(item["text"])]
    weak_bullets = [
        {"line": item["line"], "phrases": [phrase for phrase in WEAK_PHRASES if phrase in item["text"].lower()]}
        for item in bullets
        if any(phrase in item["text"].lower() for phrase in WEAK_PHRASES)
    ]
    action_bullets = [
        item for item in bullets
        if re.search(r"\b(?:" + "|".join(sorted(ACTION_VERBS)) + r")\b", item["text"].lower())
    ]
    skills = find_skill_evidence(text)
    section_counts = {
        name: len(values)
        for name, values in sections.items()
        if name != "unclassified" and values
    }
    diagnostics = []
    for required in ("education", "experience", "skills"):
        if required not in found_sections:
            diagnostics.append({
                "code": "SECTION_NOT_RECOGNIZED",
                "section": required,
                "severity": "review",
                "message": "A standard section heading was not recognized in extracted text. Confirm the document uses a clear heading; this may be a parsing limitation."
            })
    if len(bullets) == 0:
        diagnostics.append({
            "code": "NO_BULLETS_DETECTED",
            "severity": "review",
            "message": "No conventional bullet markers were detected. Confirm that experience and project descriptions remain readable after extraction."
        })
    if any("\t" in line for line in lines):
        diagnostics.append({
            "code": "TAB_LAYOUT_REVIEW",
            "severity": "info",
            "message": "Tab characters were detected. Review the original document's reading order; visual layout cannot be determined from text alone."
        })
    if len(text) > 100_000:
        diagnostics.append({
            "code": "UNUSUALLY_LONG_TEXT",
            "severity": "review",
            "message": "Extracted text is unusually long. Confirm that unrelated content or duplicated pages were not included."
        })
    return {
        "schema_version": "2.0.0-dev.1",
        "analysis_scope": "deterministic_text_only",
        "line_count": len(lines),
        "word_count": len(re.findall(r"\b[\w'-]+\b", text)),
        "recognized_sections": found_sections,
        "section_line_counts": section_counts,
        "bullets": bullets,
        "bullet_summary": {
            "total": len(bullets),
            "with_numeric_or_quantified_evidence": len(metric_bullets),
            "with_recognized_action_verb": len(action_bullets),
            "with_generic_phrasing": len(weak_bullets),
            "generic_phrase_locations": weak_bullets,
        },
        "contact_presence": {
            "email_present": bool(EMAIL_RE.search(text)),
            "phone_present": bool(PHONE_RE.search(text)),
            "url_present": bool(URL_VALUE_RE.search(text) or LINKEDIN_URL_RE.search(text)),
            "linkedin_present": bool(re.search(r"linkedin\.com", text, re.I)),
        },
        "date_years_detected": sorted(set(DATE_RE.findall(text))),
        "skill_evidence": skills,
        "diagnostics": diagnostics,
        "visual_layout_assessment": "not_assessed",
        "limitations": [
            "Text extraction does not establish the original visual layout, columns, typography, or actual ATS vendor behavior.",
            "No OCR or proprietary ATS parsing is performed.",
            "A missing recognized heading is not proof that the underlying qualification is absent.",
            "Detected skills are evidence candidates; context and proficiency require human or agent review."
        ],
    }
