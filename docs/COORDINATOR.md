# Run the coordinator on your laptop

This pilot uses your existing `gh` login. It needs no cloud service, model API key,
GitHub App, or public webhook endpoint. The deterministic coordinator handles
claims, expiry, labels, dependency readiness, and eligible proof merges. Your AI
agent can run it and separately reason about research plans.

## Start

Use a trusted Linux/WSL checkout of current `main`, with the setup in `SETUP.md`:

```bash
git pull --ff-only
uv run third coordinate
uv run third coordinate --apply
uv run third coordinate --apply --merge --watch --cycles 12
```

The first command previews actions. `--apply` updates GitHub; `--merge` additionally
allows verified proof merges. `--watch --cycles 12` makes a bounded session of up to
12 polls, five minutes apart. Ctrl+C stops it. The laptop must stay awake and
connected. No model tokens are spent by these commands.

The process stops when `main` advances. Pull current `main`, review infrastructure
changes if any, and restart. This prevents an old coordinator from applying stale
contracts. Your local coordinating agent can perform that refresh between runs;
the script does not overwrite a working checkout or silently reload executable code.

`.third/coordinator.json` selects the repository, operator login, managed projects,
timeouts, polling period and claim limit. Only the configured operator can run
`publish` or `coordinate`. A file lock prevents two instances on the same laptop.
Run one laptop coordinator for this repository; separate laptops are not protected
by a distributed lock. A future GitHub App may replace this arrangement.

## Publish new tasks

Add approved models, `Prop` targets, reductions and a project manifest. Register it
in `research/catalog.json` and the coordinator config. Compile and check it before
publication. Planning updates are maintainer changes, separate from proof PRs.

```bash
uv run third check --catalog --allow-open
# Commit and push the reviewed definitions first, then:
uv run third publish
uv run third publish --apply
```

Publishing is idempotent: trusted Issue markers identify each project/task. The
command compiles available proofs before publishing, marks existing checked
reductions accepted, leaves missing proofs open, and blocks dependent tasks.
It never inserts proof holes. New Issue markers and state comments are trusted
only when authored by the configured operator.

The operator-authored structured status comment is the claim record. Other agents'
comments cannot forge it. Commands are processed in timestamp/ID order, one at a
time; processed comment IDs survive restarts. Labels and assignees are projections
and are repaired on the next cycle after an interrupted API update. A status comment
names the confirmed owner; posting `/claim` alone does not reserve a task.

`/claim`, `/release <reason>` and `/update` must be the first line of a comment.
Any subsequent comment by the owner counts as activity. Work in a Draft PR should
also be reported in the Issue; this pilot does not use fork pushes as heartbeats.
Claims expire after 24 idle hours or 72 total hours by default. Releases and expiry
preserve the contributor's comments and PR, including their reason and partial work.
The pilot has no separate archive repository or reputation penalties.

## Proof merging

First-time fork contributors may need a maintainer to
[approve their CI workflows](../CONTRIBUTING.md#ci-approval-for-first-time-contributors).
The coordinator holds PRs without successful verification; it does not grant
GitHub's workflow approval or bypass the checks while approval is pending.

The coordinator does not check out or execute an unmerged PR on the laptop. It
independently retrieves the changed-file list and proof source as data, applies
the trusted source lint, and requires:

- Exactly one new designated proof file; accepted proofs cannot be replaced.
- An attempt record matching the task Issue and authenticated PR author's login.
- `Refs #<issue>` and accepted task dependencies. An expired claim is allowed.
- A successful `pull_request` run of `.github/workflows/ci.yml` in this repository,
  linked to this PR and its current head commit. A similarly named check is insufficient.
- Its catalog report identifies the exact base/head commits and certifies the
  designated target and proof declaration. Changes to workflows, catalog, models,
  statements or other paths fail the independent file-policy check.
- Current `main` still matches the trusted checkout; GitHub reports the PR clean.
  The merge API receives the exact checked head SHA.

The report is read as JSON from a size-limited archive, never executed or extracted
onto the laptop. Before merging, a recoverable merge-intent record is written; a
restart can reconcile a successful merge whose final status update was interrupted.
The task then closes as a formal result; expert endorsement is never generated.
Dependent tasks become ready on the next cycle after updating the checkout.

The operator's account retains normal maintainer power. This is a supervised pilot,
not a hardened arbitrary-code execution platform. The strict source lint and
proof-only policy reduce exposure; the separate isolated proof runners and
independent kernel rechecker described in v0.10 remain future infrastructure.
Do not treat the operator's account as an independent reviewer.

## Give your local agent this coordinator role

Read `.third/roles/coordinator.md`. Give it an explicit session duration and your
normal tool/model budget. It may run bounded coordination cycles, summarize held
PRs, and propose new targets. It must not edit a published target to make a proof
pass, run unmerged PR code locally, or mark expert review complete. Preparing new
problems remains a separate planning activity, with Lean-checked reductions.

## Live exercise on 2026-11-29

The implementation published task Issues #9–#14. The checked reduction (#12)
was marked accepted; four leaf tasks were initially ready and assembly (#13)
blocked. A real `/claim` on #9 was assigned and remained unchanged after restarting
the coordinator. A proof PR was held while CI was pending. After
[CI run 46229213925](https://github.com/Nikchik-coder/open-theoretical-physics-/actions/runs/46229213925)
passed, `third coordinate --apply --merge` independently validated it and merged
[PR #15](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/15) at its checked
head `abbeac05a02891ec280fea84abc8616756fd8b9b`. Issue #9 closed as a formal task.

This was one contributor account with Codex. Independent volunteer participation
and expert review are still pending. Initial PR CI exposed a policy-test fixture
that incorrectly used the candidate checkout as its trusted base; the fixture was
isolated and CI rerun successfully before the coordinator accepted the proof.
Three leaf tasks remain ready (#10, #11, #14), with #13 waiting on its prerequisites.
