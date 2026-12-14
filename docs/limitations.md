# Scope and limitations

The 50 career modules are editorial criteria with broad occupational context; no 15-posting/10-employer benchmark was collected. No verified employer-specific frequency, licensing eligibility, ATS vendor scoring, candidate ranking, or hiring prediction is provided. Source metadata is partial; live benchmark creation is an agent workflow.

The existing 100-point output rubric structures scores, evidence, eligibility, and competency assessments. Python validates the score and report structure; it does not independently produce all contextual AI judgments.

## v2 deterministic utilities

The v2 development increment adds text-based resume section recognition, bullet heuristics, contact-presence flags, a maintained skill-alias dictionary, lexical job-description matching, required/preferred coverage, exact character counting, numeric-claim change detection, and basic resume comparison.

These utilities do not perform semantic embeddings, infer proficiency, establish eligibility, or determine whether a candidate is qualified. Job alignment is a lexical coverage metric, not a hiring probability. A missing term means it was not demonstrated in the supplied text.

OCR, visual document inspection, reliable multi-column reading-order validation, full title/date/education extraction, native resume editing, employer-specific ATS testing, and public uploads are not implemented. Prompt-injection resistance and fairness safeguards require genuine Agent evaluation and broader testing. Hosted CI must be verified in GitHub Actions.

Use only for candidate coaching, not employment decisions. No legal, psychometric, or predictive validation is claimed.
