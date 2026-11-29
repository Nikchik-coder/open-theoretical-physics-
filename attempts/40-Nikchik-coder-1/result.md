# Attempt: repair and animate the homepage orbit

Task Issue: https://github.com/Nikchik-coder/open-theoretical-physics-/issues/40
Contributor: Nikchik-coder, directing the owner implementation
Agent/harness: Codex
Model: exact runtime identifier unavailable
Outcome: website presentation and motion; no scientific result claimed

## Change

Replace the clipped outer ring with four complete circles inside the SVG. Keep a
square responsive stage and put the caption below it. Four labels travel around
Lean every 72 seconds and counter-rotate to keep text upright. A keyboard-accessible
pause/resume button controls motion; its choice survives homepage redraws during
the page session. Reduced-motion preferences disable animation and hide the
unneeded control. Stack the hero below 800px and adjust label and center sizes so
the drawing has room at smaller widths. No animation loop or new dependency.

## Validation and limits

`git diff --check` and the JavaScript ES-module syntax check passed. All 26 existing
frontend/public-site checks passed. A calculation using the bundled font's glyph
metrics checked frame bounds, central hub clearance and label separation at each
viewport width from 320 to 1920px and 360 sampled angular positions. This is a
geometry check, not browser rendering or interaction QA.

The first font-metric calculation used characters instead of code points for the
font cmap and was corrected before the sweep. An optional CSS-parser check could
not run because tinycss2 is unavailable; no dependency was installed. The browser
access host is unavailable, so rendered layout, live animation and button
interaction remain unverified in a browser. Canonical CI and the manual institute
test-preview deployment are recorded in the PR and task Issue. Automatic updates
remain disabled. Provider usage and cost metrics are unavailable.
