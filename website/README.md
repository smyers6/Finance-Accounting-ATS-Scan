# Resume Studio — Finance & Accounting

Built from feat/ats-scan-v2 at b32663cab2a3d36318a15b771d3bf8b70c820152. The website branch is feat/resume-studio. The Python CLI, MIT license, Skill, tests and examples remain intact.

## Run or deploy

From website run the following with Node 22+ and Python 3.11+.

    npm ci --ignore-scripts
    python build.py
    python -m http.server 8133 --bind 127.0.0.1 -d dist

Open http://127.0.0.1:8133/ and choose Try a sample resume. The distributed ZIP includes a prebuilt dist so only the last command is needed to serve that copy. Direct file URLs cannot load the module workers.

For production, serve only the contents of dist on an isolated HTTPS origin with .mjs as text/javascript and .wasm as application/wasm. Keep filenames and nested directories intact. Do not rewrite asset requests to index.html. Use no third-party scripts. A restrictive host must permit same-origin workers, WebAssembly and loading the Python standard library. Figma Make accepted a static import. Preview, publication, hosting cost, permissions and public runtime compatibility remain unverified because the publishing browser lacks WebGL.

## Architecture and assessment

PDF.js extracts selectable text and paints the original pages. Work is queued because this version shares page mapping across documents. Text lines are heuristic, especially in columns. Text annotations use extracted line numbers. Edited copies are text documents. The original PDF never changes.

A module worker runs local Pyodide. build.py bundles four original Python modules and uses AST extraction to include grade and summarize verbatim without the CLI schema dependencies. The browser bridge loads all 50 role records and the existing aliases and rubric. The JS controller combines document state, view rendering, persistence, comparisons and export. No AI service is connected.

Studio 1 is an educational proxy. Structure gets 4/5 for two recognized headings with content or 5/5 for more, otherwise unavailable. Clarity is 4 times the share of bullets opening with a recognized action verb. Conciseness is 3 times the share at or below 150 characters excluding markers and surrounding spaces. Each rounds to the nearest quarter using Python round. No bullets leaves both unassessed. Only 12 of 100 points can be assessed. Scores use the engine's redacted bullet text. Correct extraction errors before interpreting results. No additional deductions for a missing metric. All other judgments require human review. Progress groups equal coverage. Career and stage guidance and job coverage do not affect the subtotal. Job matching uses the original dictionary, 75% required and 25% preferred when both are present and one group alone otherwise. No recognized group means no score.

## Privacy and limits

PDF or TXT, 10 MB, 12 PDF pages, 50,000 extracted characters and 1,500 lines. No DOCX, OCR, PDF editing, vendor simulation, model-generated rewrites or applicant ranking. Close temporary work to discard it. Privacy enables IndexedDB for this browser profile only. Saved data is unencrypted and shared by tabs on this origin. Use one tab and a private profile. Clear all data from Privacy when finished. Other open tabs and exported files are independent. Quotas, browser cleanup and concurrent edits may lose data. Entire workspaces are written on save. No arbitrary draft count limit. Local downloads may contain identifying information. Contact redaction in comparison excerpts is partial. File parsing may require substantial RAM. Avoid untrusted files. Content is treated as text and PDF scripting is not executed. No telemetry or server upload is implemented. Host access logs and a third-party editor's behavior are outside the app's control.

## Verification

Install Playwright for Python and ReportLab and install Playwright Chromium. Run python browser_test.py from website. CHROME_PATH can point to a Chromium executable. OUTPUT controls screenshot location. Only use a disposable browser profile with synthetic fixtures. AXE can point to axe.min.js for a separate accessibility run that bypasses CSP for test injection. See REVIEW.md.
