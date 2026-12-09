# Finance & Accounting ATS Scan

**v1.0.0 — candidate-facing educational prototype**

Resume advice is often opaque. This project helps candidates distinguish real evidence of accounting and finance skills from keyword lists, improve resume clarity, and identify practical learning projects. It is not a proprietary ATS, hiring classifier, or interview predictor.

## What is included
- Portable Agent Skill with 50 differentiated offline career profiles across accounting, tax, advisory, capital markets, investment management and corporate finance.
- Ten agent-guided modes: comprehensive, job match, cross-career, optimization, version comparison, quick scan, recruiter perspective, development roadmap, benchmark generation and formatting diagnostics.
- Local Python utilities: PDF/DOCX/text/Markdown/JSON extraction, schema and score checks, grade calculation, report rendering, character counting, comparison and module validation.
- Twenty synthetic inputs and manual adversarial cases, two illustrative scored reports, test suite and CI workflow.

## Quick start (Windows PowerShell)
Extract the archive and open its root. Python 3.10+ is required. No API key for local utilities.

```powershell
cd finance-accounting-ats-scan
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/ats.py check-modules
.\.venv\Scripts\python.exe scripts/ats.py validate-input examples/inputs/case-03.json
.\.venv\Scripts\python.exe scripts/ats.py report examples/sample-03.json
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Install the Agent Skill
Copy the entire `finance-accounting-ats-scan` directory into your target project's `.agents/skills/` for Codex or `.claude/skills/` for Claude Code. Install its dependencies in an approved Python environment. Open that project in your agent. Ask it to use the installed `finance-accounting-ats-scan` Skill on your own resume; in Codex you can explicitly mention `$finance-accounting-ats-scan`, in Claude Code `/finance-accounting-ats-scan`. These are documented conventions, not runtime-tested here. GitHub hosting does not install a Skill automatically. See [method](finance-accounting-ats-scan/references/method.md).

Example request: “Use finance-accounting-ats-scan to review my resume for external audit internships. Use offline mode, and report any formatting fields you cannot assess.”

## Architecture
Resume -> local extraction -> agent evidence review + selected role profile -> structured report -> deterministic validation -> Markdown report. Python does not generate the substantive AI judgment. Use actual source documents only with authorization.

## Scoring
25 formatting + 25 technical + 20 experience + 15 bullet quality + 15 organization = 100. Unassessable fields stay null, coverage and bounds are reported; no grade for incomplete scores. Scores are original rubric judgments, not ATS vendor outputs. See [sample audit review](finance-accounting-ats-scan/examples/sample-03.md) and [sample equity research review](finance-accounting-ats-scan/examples/sample-10.md); these are illustrative author judgments, not actual Codex runs.

## Research and privacy
Offline modules are original educational criteria, not independently verified employer benchmarks. The Skill directs live research when supported; sources are not retrieved automatically by Python. A broad official occupational-source registry provides context. Keep real resumes and private outputs out of Git. Local utilities make no network calls; the host agent may process content under its own data policies. See [privacy](PRIVACY.md), [security](SECURITY.md) and [limitations](docs/limitations.md).

## Testing and contribution
See [test results](docs/test-results.txt), [contribution guide](CONTRIBUTING.md), [release checklist](docs/release.md), and [MIT license](LICENSE). GitHub Actions is configured but hosted runs are unverified. No guarantee of hiring outcomes or production readiness.
