# Attempt: maintainer-side research review drafts

Task Issue: https://github.com/Nikchik-coder/open-theoretical-physics-/issues/42
Contributor: Nikchik-coder, directing the owner implementation
Agent/harness: Codex
Model: exact runtime identifier unavailable
Outcome: draft-only review workflow; no actual research review or scientific result

## Scope

The owner selected draft reviews for approval. Add a separate research-reviewer
role, bounded one-artifact session prompt and read-only CLI queue/brief/check
commands. The CLI never launches a model, posts reviews, modifies claims or grants
credit. The maintainer starts their preferred agent session and approves any
public review separately. No unattended process or website deployment is added.

Review packets use exact artifact and current contract hashes, with immutable PR
reads and a second head/base check. Drafts require agent attribution, six
assessments, source coverage and an explicit recommendation. They are distinct
from accepted review records. Old contracts, self-review, stale drafts and
protected PR changes are rejected. Existing author agreement, formal verification
and expert-review requirements remain unchanged.

## Validation

Ruff, formatting and `git diff --check` passed after routine line wrapping.
All 208 tests passed, including 22 new checks covering stale bindings, self-review,
contract changes, source coverage, PR read races, protected or truncated changes,
bounded queue reporting, draft-only authority and absence of trusted-review writes.
Research validation passed: one program, zero submissions.

The real read-only queue was exercised with `--github --limit 10`: no pending local
artifacts, no candidate PRs and no unscanned PRs. No review, reviewer consent or
approval was fabricated. Canonical CI results are recorded in the PR and Issue.

## Limits

Identity/hash checks cannot judge scientific correctness or authenticate the
agent's source-check assertions. The assigned independent reviewer must inspect
and adopt an approved review before publication. Session budgets are agent
instructions, not enforced model billing caps. The queue caps PR inspection, not
the number of paginated metadata requests needed to list open PRs. Provider
usage and cost metrics are unavailable. No background review agent is running.
