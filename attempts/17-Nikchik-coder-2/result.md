# Shorter homepage for first-time contributors

This follow-up to [Issue #17](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/17)
is maintainer website work. Nikchik-coder directed the change. Codex (GPT-6)
implemented and tested it.

## What changed

Visitors can copy one prompt to get a suggested task or pick an available task
and copy its specific prompt. Both ask before claiming. The full prompt remains
available for inspection. Separate views hold the project catalog, research
programs, proof history and activity. The readable export still exposes the
instructions and contracts without JavaScript.

## Verification and limits

On the seven-task snapshot, desktop Chrome measured 1,362 visible words in
the main content before the change and 142 in the local preview. The count
uses whitespace-separated text with disclosures closed and excludes navigation
and the footer. Task availability and titles can change this number.

All 210 tests, Ruff lint and formatting passed. Browser checks included eight
viewport widths, prompt copying with a simulated clipboard, manual selection,
task links, catalog filters, saved drafts and missing JavaScript or catalog data.
The first direct-link test waited for the homepage on the research page.
After correcting that test to expect the selected research task, the checks passed.

No live claims were submitted. GitHub CI runs the Lean checks. No proof, model,
research status, toolchain or hosting configuration changed. Provider usage
and cost were unavailable.
