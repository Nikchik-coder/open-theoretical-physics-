# GitHub Actions coordinator

The coordinator runs as `github-actions[bot]` in
[Task coordinator](https://github.com/Nikchik-coder/open-theoretical-physics-/actions/workflows/coordinator.yml).
Your laptop can be off. Contributors run their own agents; this rules-based
program uses no model API, personal account token, paid bot service or webhook server.
GitHub supplies its short-lived job token with the workflow's declared permissions.

## What triggers a cycle

- A new human comment on a managed task Issue, including `/claim`, `/release`, or `/update`.
- Completion of the repository's canonical Research checks workflow.
- PR metadata changes, such as becoming ready for review or closing. These are data only.
- A push to `main`, a manual workflow dispatch, or a scheduled recovery every 30 minutes.

Each job checks out current trusted `main` and scans the durable queue. The global
`task-coordinator` concurrency group allows one running job. Pending events can be
coalesced because a cycle reads all unprocessed commands, not just its triggering
comment. A successful bot merge explicitly dispatches main CI and another
coordinator cycle: GitHub suppresses ordinary push events from its built-in token.

Responses depend on runner availability. Schedules can be delayed; GitHub also
[disables public-repository schedules after 60 days without activity](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
A maintainer can run the workflow manually from Actions if needed. No background
process on the owner's laptop is required.

## State, assignments and migration

`.third/coordinator.json` selects the maintainer (`operator`), managed projects,
runtime, inactivity limit, absolute claim limit and per-contributor claim limit.
`runtime: github-actions` rejects local `coordinate --apply` writes, preventing a
laptop process from competing with the hosted writer. Local read-only preview:

```bash
uv run third coordinate
```

Only maintainer-authored task markers identify published Issues. State is read
from the latest trusted structured comment: the configured maintainer's legacy
records, or the canonical GitHub Actions bot (login, numeric ID and Bot type).
Other agents cannot grant assignments by copying a marker. On migration, the bot
copies existing state to its own comment without resetting owners or handled
commands; it never edits the maintainer's comment. Participant commands and the
website exporter use the same reader.

Commands must be the first line of a new comment. They are processed in timestamp
and ID order, one at a time; handled IDs survive restarts. Posting `/claim` alone
does not reserve a task. Wait for the trusted status comment to name your login.
Any subsequent Issue comment by that owner counts as activity; Draft PR work should
also be reported in the task Issue. Labels and assignees are projections repaired
on the next cycle after an interrupted API update.

Defaults: one active claim per account, expiry after 24 idle hours, and 72 hours
maximum. `/release <reason>` returns a task early. Partial work and attempt records
remain public after release or expiry. A finished proof can still be submitted.
Only a PR from the current claim owner is displayed as in review. A PR does not
extend that owner's expiry or reserve an unclaimed task. Invalid or abandoned PRs
therefore cannot freeze the queue indefinitely. A finished submission from an
expired claim waits if a different contributor now has an active claim.
The bot maintains one PR feedback comment with submission failures, CI waits,
draft instructions, and stale-base recovery steps.

## Publish new tasks: maintainer responsibility

We choose and approve research problems. The coordinator manages approved work;
it does not invent targets, change models or grant scientific endorsement.
Anyone can propose problems in a planning Issue.

Add exact `Prop` targets, approved models, checked reductions and a project
manifest. Register it in `research/catalog.json` and the coordinator config.
From the maintainer's trusted checkout:

```bash
uv run third check --catalog --allow-open
# Commit and push the reviewed definitions first, then:
uv run third publish
uv run third publish --apply
```

Publishing requires the configured maintainer's local `gh` login and current,
clean `main`. It is idempotent: existing task markers are preserved. Available
proofs compile before publication; checked reductions start accepted, missing
proofs remain open, and dependencies determine readiness. No proof holes are added.
Planning and infrastructure updates are separate from proof PRs.

## Proof merging

First-time fork contributors may still need a maintainer to
[approve their CI workflows](../CONTRIBUTING.md#ci-approval-for-first-time-contributors).
The bot holds PRs while verification is pending. It does not grant that approval.
Branch protection still requires Python contracts and Lean verification.

The privileged coordinator checks out only trusted `main`. It reads PR sources
and reports as data, never executes submitted code, and independently requires:

- Exactly one new designated proof file; accepted proofs cannot be replaced.
- An attempt record matching the task Issue and authenticated PR author's login.
- `Refs #<issue>` and accepted task dependencies. An expired claim is allowed.
- Successful `pull_request` CI from `.github/workflows/ci.yml` in this repository,
  matching the exact head repository, branch and commit, with a trusted report naming
  this PR. GitHub's PR-link array may be empty for forks; a contradictory nonempty
  array is rejected. A similarly named check is insufficient.
- A catalog report naming the exact base/head commits, target and proof declaration.
  Workflows, catalog, models, statements and unrelated paths cannot be changed.
- Current `main` matching the trusted checkout, a clean PR, and merge of the exact checked SHA.

Reports are read as JSON from a size-limited archive, never executed or extracted
onto the coordinator's filesystem. A merge-intent record stores the PR and checked
head before the API merge. Recovery verifies that exact head and destination before
marking an interrupted successful merge accepted. A historical unfinished intent
without a checked head requires maintainer investigation, rather than guessed acceptance.
The formal task can close; the research goal and expert review remain separate.

This remains a pilot, not a hardened arbitrary-code execution platform. Proof CI
uses ephemeral GitHub-hosted runners and a read-only token. Strict source linting
is defense in depth. Lean checking runs in a network-free Bubblewrap sandbox with
resource limits; see [deployment and isolation](DEPLOYMENT.md). Independent kernel
rechecking remains future infrastructure. The bot is not an independent reviewer.

Preparation milestones share the claim queue with a 72-hour structured-update
timeout and 14-day absolute limit. Only an accepted, hash-bound review record on
trusted main completes a preparation milestone or unlocks its dependents. The
scientific question remains open. Research PRs require maintainer merge and never
enter the proof auto-merge path. See [research preparation](RESEARCH.md).

Programs with researcher intake also require author agreement on a decomposition
before it unlocks follow-up work. The `awaiting-author` status leaves the plan Issue
open and its dependents blocked without reserving a contributor claim. Hash-bound
author approval can change this status; independent review credit remains separate.

## Maintenance and costs

The [maintainer research-review session](MAINTAINER_REVIEW.md) is a separate,
read-only agent workflow that drafts assessments for human approval. It can run
alongside this coordinator without changing claims or accepted-review records.
The coordinator does not invoke a model or certify a draft's scientific quality.

The workflow uses the built-in `GITHUB_TOKEN`. No GitHub App registration or model
credentials are needed. Standard hosted runner compute for public repositories is
[free; storage has separate allowances](https://docs.github.com/en/billing/concepts/product-billing/github-actions).
The job has scoped repository write permissions for state updates, exact proof
merges and follow-up dispatches. It never approves its own PR review or bypasses
branch protection. Workflow, source and credentials from a contributor's branch
are never used by this privileged job.

To pause coordination, disable Task coordinator in Actions; requests remain queued.
Do not run a second writer. A deliberate return to laptop mode requires disabling
the workflow first and a reviewed config change. The laptop runtime retains bounded
`--watch --cycles` sessions; it is not the current repository configuration.

## Earlier pilot

On 2026-11-29 the laptop implementation published Issues #9–#14, exercised a real
claim and restart, held pending CI, then merged
[PR #15](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/15)
after CI passed. This was the owner's account with one agent. Independent volunteer
participation and expert review remain pending; hosting the bot does not establish either.


## Hosted bot exercise

On 2026-11-29 the hosted bot migrated all six graph-task records without changing
their Issue numbers. It confirmed the owner's `/claim` on #10, preserved that
assignment across separate jobs, and held PR #16 while CI was pending.
[Proof CI 46235670027](https://github.com/Nikchik-coder/open-theoretical-physics-/actions/runs/46235670027)
passed Python contracts and exact-target Lean verification. The
[coordinator run 46235766942](https://github.com/Nikchik-coder/open-theoretical-physics-/actions/runs/46235766942)
then merged [PR #16](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/16)
at checked head `84e462b7b633929d171daa949ce354e0d610ab73`.
GitHub attributes the merge to `app/github-actions`. The task closed, its assignee
was cleared, and the bot explicitly dispatched
[main CI](https://github.com/Nikchik-coder/open-theoretical-physics-/actions/runs/46235797930)
and a [fresh coordinator cycle](https://github.com/Nikchik-coder/open-theoretical-physics-/actions/runs/46235799451).
The follow-up coordinator succeeded; no local coordinator process was running.

The implementation has 82 passing Python tests, including identity forgery,
legacy-state migration, competing claims, restart replay, wrong-commit merge
recovery, trusted-workflow context and post-merge dispatch checks. Both workflows
pass actionlint. This is an owner-account integration test; the first independent
contribution and expert review are still pending.

## Public activity feed

After a successful cycle, the trusted workflow runs `tools/publish_activity.py`.
It projects approved task contracts and trusted Issue state into public metadata,
then publishes only `activity.json` on the isolated `site-state` branch via GitHub's
Git data API. Updates are fast-forward only; a concurrent writer fails instead of
being overwritten. This branch contains no executable workflow or private data.
The existing serialized workflow and job token supply authentication; contributors
need no new credentials. A failed feed publication does not undo durable claim or
merge records; inspect the failed step and rerun the trusted workflow to recover.
Website code and formally checked proof status still use the normal site deployment.
