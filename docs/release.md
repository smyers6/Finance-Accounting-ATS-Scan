# Release and maintenance
Review this repository and the test report; confirm you own or may distribute its original materials and that the neutral contributor attribution is appropriate. Third-party libraries retain their licenses; source links do not relicense external text.

Use a Git checkout of the [existing Finance-Accounting-ATS-Scan repository](https://github.com/smyers6/Finance-Accounting-ATS-Scan) and create a branch from its current default branch. If applying a ZIP release, extract both parts into a separate directory and review the differences before copying files to your checkout. Keep the relative paths and include dot-directories. Review independently edited files and obsolete paths before staging changes.

Verify the root `README.md` and `LICENSE`, `.github/workflows/tests.yml`, and `finance-accounting-ats-scan/SKILL.md`. Inspect the staged diff and run the local tests before committing. Push the reviewed branch and open a pull request. Check the Actions tab for the actual hosted run.

Description: Open-source candidate-facing resume evaluation Skill with finance and accounting career profiles, transparent scoring, and local validation utilities.
Suggested topics: agent-skills, ats, resume-analysis, accounting, finance, career-development, python, open-source.
Test actual Skill installation and manual fixtures. Create a release tagged v1.0.0 and attach the ZIP if desired.
Future v1.1: independently research role-specific employer benchmarks, improve visual extraction and typed report sections, evaluate cross-career and adversarial model behavior, add accessibility checks and optional interface. Maintain benchmarks with dated source records, distinguish old and new rubric versions, rerun tests on every change.
