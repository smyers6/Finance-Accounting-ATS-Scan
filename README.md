# Finance & Accounting ATS Scan

**Stable baseline:** v1.0.0  
**Development branch:** feat/ats-scan-v2 — 2.0.0-dev.1

Finance & Accounting ATS Scan is an open-source, candidate-facing resume evaluation Skill with 50 finance and accounting career profiles, a transparent 100-point review rubric, and local Python utilities. The v2 development increment adds deterministic resume text diagnostics, job-description skill coverage, bullet checks, and resume comparison.

It is a career-development tool. It is not a proprietary ATS, employer-side candidate ranking system, hiring classifier, or interview predictor.

## Existing v1 functionality

- 50 differentiated offline career profiles.
- Ten agent-guided review modes.
- Transparent 100-point rubric: formatting (25), technical alignment (25), experience (20), bullets (15), and organization (15).
- PDF, DOCX, text, Markdown, and JSON extraction utilities.
- Input/output schemas, 20 synthetic inputs, evaluation examples, local report generation, and regression tests.
- Reusable Agent Skill.

The original 36-test result is documented in docs/test-results.txt; it is historical and must be rerun in the current environment.

## New v2 development utilities

All utilities run locally and make no network or AI calls.

- Resume text analysis: recognized sections, bullet diagnostics, contact-presence flags, skill evidence, and extraction limitations.
- Job matching: recognized required, preferred, responsibility, and unclassified skills from a supplied posting.
- Transparent job alignment: 75% required-skill coverage plus 25% preferred-skill coverage when both categories are available.
- Bullet checks: exact character count, action-verb heuristics, generic-phrase flags, and quantified-evidence prompts.
- Rewrite audit: flags numeric claims added or removed by a rewrite.
- Resume comparison: shows added and removed lines and bullets, recognized skill changes, and basic text statistics; contact values are redacted.

The job alignment percentage is lexical skill coverage in the supplied text. It is not an interview probability, eligibility decision, or proprietary ATS score. Missing matches mean "not demonstrated in the supplied resume," not "unqualified."

## Quick start (Windows PowerShell)

Extract the repository and open its root. Python 3.10+ is required.

    cd finance-accounting-ats-scan
    py -m venv .venv
    .\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
    .\\.venv\\Scripts\\python.exe scripts/ats.py check-modules
    .\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v

## v2 commands

Run these from the finance-accounting-ats-scan directory.

    python scripts/ats.py analyze-resume examples/resumes/sample-student.txt
    python scripts/ats.py match-job examples/resumes/sample-student.txt examples/jobs/audit-internship.txt
    python scripts/ats.py bullet-check "Built a Python accounting tool for 20 synthetic cases" --limit 125
    python scripts/ats.py rewrite-audit "Reviewed 20 transactions" "Analyzed 20 transactions"
    python scripts/ats.py compare-resumes examples/resumes/sample-student.txt examples/resumes/sample-student.txt

Use your own resume only in a local private directory. Do not commit it to Git.

## Install the Agent Skill

Copy the entire finance-accounting-ats-scan directory into .agents/skills/ for Codex or .claude/skills/ for Claude Code. GitHub hosting does not install a Skill automatically. Ask the agent to use finance-accounting-ats-scan on your resume and provide the target job description. See finance-accounting-ats-scan/SKILL.md.

## Scoring and interpretation

The existing 100-point rubric remains an evidence-based Agent Skill evaluation with deterministic validation; Python does not independently generate all contextual judgments. The new job matcher is a separate deterministic skill-coverage metric. See finance-accounting-ats-scan/references/method.md and finance-accounting-ats-scan/references/job-match-method.md.

## Privacy, fairness, and limitations

Local utilities make no network calls. Resume analysis returns contact-presence flags rather than extracted contact values. Keep real resumes and private reports out of Git. The tool must not infer protected characteristics or penalize career breaks, nontraditional education, names, photographs, or employment gaps. See PRIVACY.md, SECURITY.md, and docs/limitations.md.

Visual layout inspection, OCR, proprietary ATS testing, semantic matching, full eligibility extraction, native resume editing, and genuine Agent model evaluations are not implemented in this development increment. See docs/v2-status.md.

## Testing

The v2 development branch passed 59 automated test methods across Ubuntu and Windows using Python 3.10 and 3.12. See docs/v2-test-results.txt. GitHub Actions is configured for pushes and pull requests; verify future runs before describing them as passing.

Run python -m unittest discover -s tests -v from the Skill directory. Preserve the MIT license and original career profiles.

## Resume Studio for the browser

The [website](website/README.md) provides local PDF review, draft comparison, bullet editing, career guidance and job matching. It adds an automated 100-point estimate across 23 criteria. The original CLI and Skill remain available independently.
