# Resume Studio design notes

The first screen shows the issue the editor helps solve. An invoice review starts as “Helped with invoices” and ends with the amount Alex prevented the company from overpaying. The candidate, employer, school and figures are fictional.

## Type and color

Use locally bundled Inter with tabular figures. Ink #171a18 carries the main copy on ivory #f8f7f2. White sheets and rules in #d8dbd6 separate the document from its controls. Navy #203348 carries editorial notes. Emerald #08674c highlights the selected line and gains. Regressions include a minus sign and a heading. Uploaded PDF pages keep their own typography.

## Interaction

GSAP ScrollTrigger follows a sticky document on large screens. Framer Motion rotates the page toward level as revisions settle. Each changed line remains real text. Compact screens and reduced motion settings have direct version controls. In Review, open a bullet from extracted text with a click, Enter or Space. Drag the divider or use the arrow keys. Double-click restores the default split. Narrow screens switch between feedback and the document.

## Figma source

The development plugin in figma contains the Inter components, desktop states, mobile composition and prototype connections. Use a blank Figma Design file in the desktop app. Import manifest.json through Plugins, Development, Import plugin from manifest, then run Resume Studio / Evolution. If a local plugin ID is required, create a new development plugin and use its ID in the manifest. The script reuses a blank current page and creates two additional pages. The initial remote prototype attempt hit a self-link error and the Starter tool limit. The corrected source skips self-links. It was syntax checked but has not been run to completion in Figma.
