# Attempt: compact research disclosure spacing

Task Issue: https://github.com/Nikchik-coder/open-theoretical-physics-/issues/38
Contributor: Nikchik-coder, directing the owner implementation
Agent/harness: Codex
Model: exact runtime identifier unavailable
Outcome: website presentation fix; no scientific result claimed

## Change and validation

Adjacent source-details rows inside a preparation program now have a 12px top
margin instead of inheriting the general 48px margin. The selector applies to
the interactive research board and readable static task list. Summary padding,
click targets and other source-details sections are unchanged.

Inspected both renderers for the adjacent sibling structure and CSS scope.
`git diff --check` passed. No new tests were added for this CSS-only change.
The browser access host is unavailable, so no rendered layout or interaction
verification is claimed. Canonical CI and manual institute-preview deployment
results are recorded in the PR and task Issue. The updater timer stays disabled.
Provider usage and cost metrics are unavailable.
