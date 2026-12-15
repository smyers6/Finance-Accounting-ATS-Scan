# Resume Studio — Finance & Accounting

The website lives on feat/resume-studio. The original Python CLI, tests, MIT license, profiles and Skill remain intact.

## Open the download

Extract the offline ZIP and open resume-studio.html in current Chrome or Edge. Choose Try the example or drop a searchable PDF anywhere in the app. The embedded Python and PDF runtimes account for most of the file size.

## Fixes and suggestions

Open Review and look directly below the score. On narrow screens choose Show fixes & feedback. The list combines the scoring engine’s per-bullet checks with document and career criteria that lost points. Use the line link to verify the source and Edit bullet to revise a copy. Suggested wording is a template. Replace brackets with facts you can support. Mark reviewed changes the checklist only and is tracked separately by role, stage and draft.

Download PDF or Excel (.xlsx) in Review or Export. Both reports contain the current draft’s score, priorities, line references, evidence, fixes, optional wording and review status. Excel adds editable status cells, notes and a category breakdown. Downloads stay on your device and may include personal excerpts. The full print report is still available. The offline export bundle uses jsPDF, ExcelJS and the same Inter family as the app. FontTools converts the web font into the two static PDF weights at build time.

## Build and serve

From website with Node 22+ and Python 3.11+ run

    python -m pip install "fonttools[woff]>=4.50"
    npm ci --ignore-scripts
    npm run build
    python -m http.server 8133 --bind 127.0.0.1 -d out

Open http://127.0.0.1:8133/ in a browser. The source distribution includes a prebuilt out folder. For a portable HTML file run npm run portable. For development run npm run dev. Rebuild after changes to the static assets or Python sources.

Serve the contents of out at the root of an isolated HTTPS origin. Preserve paths, .mjs and .wasm MIME types and allow same-origin workers and WebAssembly. The Next.js export requires HTTP. Only the portable HTML runs directly from disk.

Next.js and TypeScript provide the site shell and interactive story. Tailwind utilities and custom CSS style both builds. GSAP ScrollTrigger and Framer Motion handle the landing page. The offline edition bundles the same React story with esbuild. demo.py runs the browser scoring bridge during the build. The four sample documents are scored again locally when opened. The separate invoice checklist in demo.py gives one point for each visible writing check.

## Architecture and assessment

PDF.js extracts selectable text and paints the original pages. Work is queued because this version shares page mapping across documents. Text lines are heuristic, especially in columns. Text annotations use extracted line numbers. Edited copies are text documents. The original PDF never changes.

A module worker runs local Pyodide. build.py bundles four original Python modules and uses AST extraction to include grade and summarize verbatim without the CLI schema dependencies. The browser bridge loads all 50 role records and the existing aliases and rubric. The JS controller combines document state, view rendering, persistence, comparisons and export. No AI service is connected.

Studio 2.1 gives an automated 100-point estimate using all 23 rubric weights, the repository's summarize function, and its grade thresholds. Individual scores are rounded to quarter points. Expand categories for the measured evidence. This is a separate browser methodology. The original agent can leave items unassessed and apply contextual judgment, so its results may differ. No 12-point subtotal is rescaled.

- Formatting (25) measures text corruption and volume, distinct headings, PDF font size and page bounds, field types and marker consistency. Text-only drafts substitute a line wrapping proxy for original layout. A PDF and an edited text draft may therefore differ for presentation reasons.
- Technical alignment (25) uses distinct profile terms, action lines, methods, applied tools, terminology in context and measurable detail. Software such as Excel counts under tools only. Other competencies earn half core credit outside a bullet and full credit in a bullet. Field vocabulary includes aliases for common wording. Lexical matches do not verify proficiency.
- Experience (20) includes project and work actions, education, project artifacts, leadership and stage-specific evidence. Students can demonstrate skills through projects.
- Bullet quality (15) measures the share with direct openings, specific context, results or beneficiaries and concise phrasing. Written quantities and deliverables count. A number is optional.
- Organization (15) measures the opening hierarchy, early role evidence, links between actions and results, and supporting sections.

Select a career on Review or Profiles after dropping a PDF. Each change recalculates all drafts, including archived versions. The last selection wins during rapid changes. Equal evidence can produce ties, and several scores can fall in the same letter band. The PDF stays in view during a Review change. The comparison line shows the previous selection for the same draft. New uploads inherit the active field. Job coverage stays independent. Old Studio 1 drafts are rescored on load and their obsolete note statuses reset. For reproducible checks run python score_test.py after building. The portable PDF renderer can use a main-thread fallback.

## Privacy and limits

PDF or TXT, 10 MB, 12 PDF pages, 50,000 extracted characters and 1,500 lines. No DOCX, OCR, PDF editing, vendor simulation, model-generated rewrites or applicant ranking. Close temporary work to discard it. Privacy enables IndexedDB for this browser profile only. Saved data is unencrypted and shared by tabs on this origin. Use one tab and a private profile. Clear all data from Privacy when finished. Other open tabs and exported files are independent. Quotas, browser cleanup and concurrent edits may lose data. Entire workspaces are written on save. No arbitrary draft count limit. Local downloads may contain identifying information. Contact redaction in comparison excerpts is partial. File parsing may require substantial RAM. Avoid untrusted files. Content is treated as text and PDF scripting is not executed. No telemetry or server upload is implemented. Host access logs and a third-party editor's behavior are outside the app's control.

## Verification

Install Playwright for Python and ReportLab and install Playwright Chromium. Run python browser_test.py from website. CHROME_PATH can point to a Chromium executable. OUTPUT controls screenshot location. Only use a disposable browser profile with synthetic fixtures. AXE can point to axe.min.js for a separate accessibility run that bypasses CSP for test injection. See REVIEW.md.
