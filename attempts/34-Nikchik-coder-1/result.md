# Attempt: website research submission portal

Task Issue: https://github.com/Nikchik-coder/open-theoretical-physics-/issues/34
Contributor: Nikchik-coder, directing the owner implementation
Agent/harness: Codex
Model: exact runtime identifier unavailable
Outcome: website implementation; no scientific result or research submission claimed

## Scope and method

Add a dedicated `#submit-research` route with desktop/mobile navigation, homepage,
footer and preparation links. A checklist asks researchers to provide useful task
stages, outputs, review criteria, dependencies, connection to the parent and gaps.
The form also supports assisted decomposition and research before planning.

The portal collects a draft and continues to the existing GitHub intake using the
researcher's own account. GitHub supplies the final review/publication step; no
backend, credentials or automatic submission is added. A single HTML template
serves the interactive route and readable static export. Drafts remain in page
memory during navigation and are not overwritten by catalog/activity updates.
Long encoded drafts receive a full copy fallback instead of truncated prefills.
No consent/review checkbox is automatically accepted.

## Verification

Ruff and all 186 tests passed. Checks cover shared static form rendering, labels,
required/optional fields, existing GitHub field IDs, missing inputs, repository
validation, Unicode/Markdown encoding, long-draft preservation, and the established
research/proof boundaries. Both JavaScript files parsed as ES modules. An initial
plain Node syntax command used CommonJS mode and was corrected to module mode;
no dependency or package configuration change was needed.

The required isolated Lean checks and canonical CI results are recorded in the
PR and Issue updates. Existing formal targets, program contracts, toolchain and
lockfiles remain unchanged. Only the existing institute test preview is to receive
a manual update; its automatic updater remains disabled.

## Limits

The browser access host is unavailable, so no visual layout or authenticated
end-to-end GitHub submission test is claimed. No test proposal was actually posted.
URL prefill follows GitHub's documented issue-form behavior; researchers review
it on GitHub before submitting. Schemas, contributor credit, author approval and
scientific acceptance remain unchanged. Provider usage/cost metrics are unavailable.
