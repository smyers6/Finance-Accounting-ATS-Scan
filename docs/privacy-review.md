Local regex scan for email addresses, common API key patterns and US phone patterns: []
Public fixtures are synthetic candidate IDs and no actual resumes were included. No guarantee of detection of all secrets. No external publication.


## v2 local-analysis review

The v2 resume diagnostics and comparison utilities run locally and contain no network client. The synthetic example uses a reserved .test email domain and fictional names. The analyzer returns contact-presence flags rather than extracted contact values and redacts detected email addresses, US-style phone numbers, LinkedIn profile URLs, and ordinary http/www URLs from evidence excerpts and displayed line changes.

This is pattern-based redaction, not a guarantee that every possible personal identifier is detected. Users must keep real resumes and private analysis reports outside the public repository. No public resume-upload service or remote storage is implemented.
