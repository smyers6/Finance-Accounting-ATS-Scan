# Resume Studio design notes

The first screen shows the issue the editor helps solve. An invoice review starts as “Helped with invoices” and ends with the amount Alex prevented the company from overpaying. The candidate, employer, school and figures are fictional.

## Type and color

Use locally bundled Inter with tabular figures. On the landing page, warm ivory headlines sit on near-black ink. Chartreuse links the primary action, score and selected sentence. Coral identifies the editor’s note. The halftone ribbon and folded wheel in app/press.tsx are original SVG artwork. The scrolled example repeats the edited sentence at reading size under the draft controls. In the workspace, light paper and dark text keep the resume readable. Regressions include a minus sign and a heading. Uploaded PDF pages keep their own typography.

## Interaction

GSAP ScrollTrigger follows a sticky document on large screens. Framer Motion rotates the page toward level as revisions settle. Each changed line remains real text. Compact screens and reduced motion settings have direct version controls. In Review, open a bullet from extracted text with a click, Enter or Space. Drag the divider or use the arrow keys. Double-click restores the default split. Narrow screens switch between feedback and the document.

## Figma source

The earlier light design’s development plugin in figma contains the Inter components, desktop states, mobile composition and prototype connections. Use a blank Figma Design file in the desktop app. Import manifest.json through Plugins, Development, Import plugin from manifest, then run Resume Studio / Evolution. If a local plugin ID is required, create a new development plugin and use its ID in the manifest. The script reuses a blank current page and creates two additional pages. The initial remote prototype attempt hit a self-link error and the Starter tool limit. The corrected source skips self-links. It was syntax checked but has not been run to completion in Figma.

## Website defaults

Use [Website-Design-Defaults.md](Website-Design-Defaults.md) when changing this interface. Ink and emerald share 162°, navy uses 211° and paper uses 48°. The focus outline and warning text have separate semantic colors. The share image is a 1200 × 630 Chromium capture of the final fictional example. Replace both social image URLs if the repository or branch moves.

## Reviewing a draft

The demo opens the selected version. Draft buttons show the actual score so readers can choose where to start. The score opens its breakdown in place. Open, Priority and Reviewed filters keep feedback manageable. Unapplied bullet edits stay with the selected draft and bullet during navigation in the current tab. Apply changes before reloading.

Compare aligns both scores with their signed change. Expand a category to check individual criteria. Swap reverses the direction of comparison. Keyboard focus and reduced motion remain available throughout.

## The working copy

Finance applicants can pull a sheet sideways to see how a single invoice bullet becomes an accomplishment. Keep the Inter scale, ivory paper, ink background and acid highlighter. Use coral for the editor's note. A horizontal drag advances one version after 40 pixels, with a short return to rest. Vertical scrolling stays native. Arrow keys and draft buttons offer equivalent navigation. Reduced motion skips the sheet movement. Highlight new language in the transcript, leaving repeated words in ivory.
