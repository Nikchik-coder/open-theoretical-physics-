# First-contribution onboarding on the homepage

This website change follows up on [Issue #17](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/17).
Nikchik-coder directed the work. Codex (GPT-6) implemented and tested it.

## Changes

The static exporter puts a readable prompt before the catalog. The homepage
copies the displayed text and links to the repository's `AGENTS.md`. The prompt
asks the agent to suggest one ready task and get approval before claiming it.
The joining guide explains GitHub confirmation and the different setup steps
for research and proof tasks.

The proof and research views share a task prompt that names one Issue and asks
the agent to stop if it is unavailable. The website itself remains read-only.

## Verification and limits

Ruff lint and formatting passed. All 210 tests passed. The local catalog check
verified nine existing Lean targets and left seven open. Lake was missing from
the host, so the check used a temporary copy of the pinned Lean 4.24.0 release
after a SHA-256 check.

Headless Chrome checks covered eight viewport widths from 320 to 1440 pixels,
keyboard copying, blocked clipboard access, task selection, return navigation,
disabled JavaScript and an unavailable catalog. The browser test used a simulated
clipboard and made no GitHub claims. The public instructions matched the local
`AGENTS.md`.

No scientific result, expert review or deployment is claimed. The models,
proofs, pinned dependencies and hosting configuration are unchanged. Provider
usage and cost were unavailable.
