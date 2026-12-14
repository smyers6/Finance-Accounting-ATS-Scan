"""Line-level resume version comparison with contact-value redaction."""
from __future__ import annotations

from difflib import SequenceMatcher
from typing import Any

from resume_intelligence import BULLET_RE, analyze_resume_text, redact_contact_values


def compare_resume_texts(before: str, after: str) -> dict[str, Any]:
    if not isinstance(before, str) or not isinstance(after, str):
        raise TypeError("Resume versions must be strings.")
    if not before.strip() or not after.strip():
        raise ValueError("Both resume versions must contain text.")

    before_lines = before.splitlines()
    after_lines = after.splitlines()
    matcher = SequenceMatcher(a=before_lines, b=after_lines, autojunk=False)
    added_lines: list[dict[str, Any]] = []
    removed_lines: list[dict[str, Any]] = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag in {"delete", "replace"}:
            removed_lines.extend(
                {"line": index + 1, "text": redact_contact_values(line.strip())}
                for index, line in enumerate(before_lines[i1:i2], start=i1)
                if line.strip()
            )
        if tag in {"insert", "replace"}:
            added_lines.extend(
                {"line": index + 1, "text": redact_contact_values(line.strip())}
                for index, line in enumerate(after_lines[j1:j2], start=j1)
                if line.strip()
            )

    before_analysis = analyze_resume_text(before)
    after_analysis = analyze_resume_text(after)
    before_skills = set(before_analysis["skill_evidence"])
    after_skills = set(after_analysis["skill_evidence"])
    before_sections = set(before_analysis["recognized_sections"])
    after_sections = set(after_analysis["recognized_sections"])

    added_bullets = [
        item for item in added_lines
        if BULLET_RE.match(after_lines[item["line"] - 1])
    ]
    removed_bullets = [
        item for item in removed_lines
        if BULLET_RE.match(before_lines[item["line"] - 1])
    ]

    return {
        "schema_version": "2.0.0-dev.1",
        "comparison_scope": "deterministic_line_and_text_comparison",
        "same_text": before == after,
        "before": {
            "word_count": before_analysis["word_count"],
            "bullet_count": before_analysis["bullet_summary"]["total"],
            "recognized_sections": before_analysis["recognized_sections"],
        },
        "after": {
            "word_count": after_analysis["word_count"],
            "bullet_count": after_analysis["bullet_summary"]["total"],
            "recognized_sections": after_analysis["recognized_sections"],
        },
        "changes": {
            "added_lines": added_lines,
            "removed_lines": removed_lines,
            "added_bullets": added_bullets,
            "removed_bullets": removed_bullets,
            "skills_added": sorted(after_skills - before_skills),
            "skills_removed": sorted(before_skills - after_skills),
            "sections_added": sorted(after_sections - before_sections),
            "sections_removed": sorted(before_sections - after_sections),
        },
        "limitations": [
            "Line-level changes do not establish that the newer resume is stronger.",
            "No 100-point score is calculated by this text comparator.",
            "Review factual accuracy and the original document layout separately.",
            "Email addresses, phone numbers, and profile URLs are redacted from displayed change excerpts."
        ],
    }
