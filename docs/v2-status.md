# Version 2 development status

Branch: feat/ats-scan-v2  
Development label: 2.0.0-dev.1

## Implemented in this development increment

- Deterministic text-based resume section recognition and diagnostics.
- Contact-field presence checks without returning extracted email or phone values.
- Contact-value redaction in skill excerpts, bullet output, and version-comparison changes.
- Bullet counts, action-verb heuristics, generic-phrase flags, and quantified-evidence indicators.
- Maintained skill-alias dictionary for common accounting, audit, tax, finance, analytics, and software terms.
- Job-description skill extraction by recognized required, preferred, responsibility, and unclassified sections.
- Transparent lexical skill-coverage score with separate required and preferred coverage.
- Explicit separation of skill coverage from eligibility assessment.
- Exact Python character counting with optional bullet-marker exclusion.
- Numeric-claim change detection for rewritten bullets.
- Deterministic line-level resume comparison, including added/removed bullets and skill changes.
- Local CLI commands integrated into scripts/ats.py.
- Synthetic job descriptions and a synthetic resume fixture.
- 59 automated test methods, including the original 36 regression tests.

## Not implemented or not verified in this increment

- AI-generated bullet rewrites: these remain Agent Skill tasks and require a model runtime.
- Semantic embedding or contextual synonym matching beyond the maintained alias dictionary.
- Full education, employer, title, date-range, certification, or eligibility extraction.
- Visual PDF/DOCX layout inspection, OCR, or vendor ATS testing.
- Native DOCX/PDF resume editing or export.
- Employer-specific recruiting benchmarks based on a fresh, independently coded posting sample.
- Hosted website or public resume-upload service.
- Genuine model/Agent evaluation runs.
- Fairness validation on representative real-world resume data.

## Validation

GitHub Actions run 10 passed on Windows and Ubuntu with Python 3.10 and 3.12. Each of the four matrix jobs passed all 59 tests. See docs/v2-test-results.txt for the recorded results.

These are deterministic software tests on synthetic fixtures, not evidence of real-world ATS performance or hiring outcomes.
