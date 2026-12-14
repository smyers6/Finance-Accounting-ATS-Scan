"""Deterministic resume bullet diagnostics and factual-change checks."""
from __future__ import annotations

import re
from typing import Any

BULLET_PREFIX = re.compile(r"^\s*(?:[•●▪◦‣*-]|\d+[.)])\s*")
NUMBER_RE = re.compile(
    r"(?<![A-Za-z])(?:\$|USD\s*)?\d[\d,]*(?:\.\d+)?\s*(?:%|percent|×|x|K|M|B|hours?|days?|weeks?|months?|years?)?",
    re.I,
)
WEAK_PHRASES = (
    "responsible for", "duties included", "helped with", "worked on",
    "assisted with", "tasked with",
)
ACTION_VERBS = {
    "analyzed", "automated", "built", "calculated", "created", "delivered",
    "designed", "developed", "evaluated", "executed", "implemented", "improved",
    "increased", "led", "managed", "prepared", "reconciled", "reduced",
    "reviewed", "streamlined", "tested", "trained", "validated", "generated",
    "coordinated", "modeled", "modelled", "forecasted",
}


def strip_bullet_marker(text: str) -> str:
    return BULLET_PREFIX.sub("", text, count=1)


def count_characters(text: str, limit: int | None = None, exclude_bullet_marker: bool = False) -> dict[str, Any]:
    if not isinstance(text, str):
        raise TypeError("Text must be a string.")
    counted = strip_bullet_marker(text) if exclude_bullet_marker else text
    count = len(counted)
    return {
        "characters": count,
        "limit": limit,
        "within_limit": None if limit is None else count <= limit,
        "difference_to_limit": None if limit is None else limit - count,
        "counting_method": "Python Unicode code points; spaces and punctuation included; newline characters count individually.",
        "bullet_marker_excluded": exclude_bullet_marker,
    }


def inspect_bullet(text: str, recommended_limit: int = 150) -> dict[str, Any]:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Bullet text is empty.")
    body = strip_bullet_marker(text).strip()
    first_word = re.match(r"[A-Za-z]+", body)
    starts_with_action = bool(first_word and first_word.group(0).lower() in ACTION_VERBS)
    weak = [phrase for phrase in WEAK_PHRASES if phrase in body.lower()]
    quantified = bool(NUMBER_RE.search(body))
    flags = []
    if not starts_with_action:
        flags.append("Consider opening with a precise action verb.")
    if weak:
        flags.append("Replace generic phrasing where possible: " + ", ".join(weak))
    if not quantified:
        flags.append("Consider whether a truthful scale, deliverable, or outcome can be added; do not invent a metric.")
    if len(body) > recommended_limit:
        flags.append("Consider shortening the bullet to improve scanability.")
    return {
        "characters": len(body),
        "recommended_limit": recommended_limit,
        "starts_with_recognized_action_verb": starts_with_action,
        "generic_phrases": weak,
        "numeric_or_scale_evidence_present": quantified,
        "flags": flags,
        "note": "A bullet does not need a number to be strong. This is a diagnostic, not an automatic quality score."
    }


def _numeric_claims(text: str) -> list[str]:
    return [match.group(0).strip() for match in NUMBER_RE.finditer(text)]


def audit_rewrite(original: str, revised: str) -> dict[str, Any]:
    if not isinstance(original, str) or not isinstance(revised, str):
        raise TypeError("Original and revised bullets must be strings.")
    before = _numeric_claims(original)
    after = _numeric_claims(revised)
    before_remaining = list(before)
    added = []
    for value in after:
        if value in before_remaining:
            before_remaining.remove(value)
        else:
            added.append(value)
    after_remaining = list(after)
    removed = []
    for value in before:
        if value in after_remaining:
            after_remaining.remove(value)
        else:
            removed.append(value)
    return {
        "numeric_claims_before": before,
        "numeric_claims_after": after,
        "new_numeric_claims": added,
        "removed_numeric_claims": removed,
        "numeric_claim_check": "flagged" if added else "no_new_numeric_claims_detected",
        "original_characters": len(strip_bullet_marker(original)),
        "revised_characters": len(strip_bullet_marker(revised)),
        "factual_review_required": True,
        "limitations": [
            "This check detects numeric claims only; it cannot prove semantic factual preservation.",
            "A human or AI reviewer must verify employers, tools, responsibilities, scope, and outcomes against the original evidence."
        ],
    }
