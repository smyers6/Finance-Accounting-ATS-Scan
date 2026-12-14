"""Command-line interface for the v2 deterministic analysis utilities."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import ats
from bullet_tools import audit_rewrite, count_characters, inspect_bullet
from job_matching import match_resume_to_job
from resume_intelligence import analyze_resume_text


def _read_text(path_value: str) -> tuple[str, list[str]]:
    path = Path(path_value).expanduser().resolve(strict=True)
    extracted = ats.extract(str(path.parent), path.name)
    return extracted["text"], extracted["warnings"]


def _print(value: object) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Local resume intelligence utilities. No network or AI calls."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("analyze-resume", help="Extract deterministic text diagnostics from a resume.")
    p.add_argument("resume_file")

    p = sub.add_parser("match-job", help="Compare recognized resume skills with a supplied job description.")
    p.add_argument("resume_file")
    p.add_argument("job_description_file")

    p = sub.add_parser("bullet-check", help="Count and inspect one resume bullet.")
    p.add_argument("text")
    p.add_argument("--limit", type=int, default=125)
    p.add_argument("--exclude-bullet-marker", action="store_true")

    p = sub.add_parser("rewrite-audit", help="Check whether a rewrite introduces or removes numeric claims.")
    p.add_argument("original")
    p.add_argument("revised")

    p = sub.add_parser("compare-resumes", help="Compare two extracted resume text files.")
    p.add_argument("before_file")
    p.add_argument("after_file")

    args = parser.parse_args()
    try:
        if args.command == "analyze-resume":
            text, warnings = _read_text(args.resume_file)
            result = analyze_resume_text(text)
            result["extraction_warnings"] = warnings
            _print(result)
        elif args.command == "match-job":
            resume, resume_warnings = _read_text(args.resume_file)
            job, job_warnings = _read_text(args.job_description_file)
            result = match_resume_to_job(resume, job)
            result["resume_extraction_warnings"] = resume_warnings
            result["job_extraction_warnings"] = job_warnings
            _print(result)
        elif args.command == "bullet-check":
            result = {
                "count": count_characters(args.text, args.limit, args.exclude_bullet_marker),
                "diagnostics": inspect_bullet(args.text, args.limit),
            }
            _print(result)
        elif args.command == "rewrite-audit":
            _print(audit_rewrite(args.original, args.revised))
        elif args.command == "compare-resumes":
            before, before_warnings = _read_text(args.before_file)
            after, after_warnings = _read_text(args.after_file)
            before_analysis = analyze_resume_text(before)
            after_analysis = analyze_resume_text(after)
            before_skills = set(before_analysis["skill_evidence"])
            after_skills = set(after_analysis["skill_evidence"])
            _print({
                "before": {"word_count": before_analysis["word_count"], "bullet_count": before_analysis["bullet_summary"]["total"]},
                "after": {"word_count": after_analysis["word_count"], "bullet_count": after_analysis["bullet_summary"]["total"]},
                "skills_added": sorted(after_skills - before_skills),
                "skills_removed": sorted(before_skills - after_skills),
                "extraction_warnings": {"before": before_warnings, "after": after_warnings},
                "limitations": ["This is a deterministic text comparison, not a quality score. Review the original documents and the actual changes."]
            })
        return 0
    except Exception as exc:
        print(
            f"Resume analysis failed ({type(exc).__name__}). Check the supported file format and input.",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
