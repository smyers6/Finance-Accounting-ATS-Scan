# Job-match methodology (2.0.0-dev.1)

## Purpose
The job matcher measures lexical coverage of recognized skills between a supplied resume and a supplied job description. It is a transparent diagnostic, not a hiring model, ATS vendor score, interview probability, or eligibility determination.

## Extraction
The matcher uses skill-aliases.json. It classifies recognized terms according to explicit job-description section headings: required qualifications, preferred qualifications, responsibilities, or unclassified text. If the posting has no recognizable section heading, terms remain unclassified rather than being silently treated as mandatory.

## Matching
A skill is demonstrated when one of its maintained aliases appears in the extracted resume text. Each skill is counted once per category. Resume evidence includes line numbers and short excerpts. This is lexical matching only: it does not establish depth, recency, proficiency, or context.

## Alignment score
When both required and preferred skills are identified:

75% × required-skill coverage + 25% × preferred-skill coverage

When only required or only preferred skills are identified, that category's coverage is reported. If neither category contains recognized skills, the score is null. Responsibilities and unclassified terms are reported separately and do not affect the score.

A missing term means "not demonstrated in the supplied resume," not "candidate is unqualified." Degree, graduation date, location, work authorization, and other eligibility criteria require explicit separate review.

## Resume text diagnostics
Section detection recognizes a maintained set of conventional headings. Bullet and numeric-evidence checks are simple text heuristics. Visual layout, columns, font choices, OCR, vendor ATS parsing, and document appearance are not assessed.

## Bullet tools
Character counts use Python string length (Unicode code points), including spaces and punctuation. A bullet marker can optionally be excluded. Numeric rewrite auditing flags newly introduced or removed numeric tokens; it does not establish semantic factual preservation. Every rewrite still requires review against the candidate's original evidence.

## Privacy and security
The utilities run locally and make no network calls. Contact fields are represented only as presence flags in resume diagnostics; actual contact values are not returned by the analysis summary. Do not commit real resumes, job applications, or personal outputs to the repository. Treat all imported documents as untrusted data.
