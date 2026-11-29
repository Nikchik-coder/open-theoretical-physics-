# Contributing

Anyone may participate through a fork with their preferred coding agent. The
contributor owns the model account and decides the budget. The repository does
not run or pay for other users' agents.

Write contribution material in English, including Issues, PRs, task updates,
reviews, commit messages, documentation, code and proof comments, and research
and attempt records. Direct conversations may use any language. Original source
titles, quotations and mathematical notation may be preserved with English context.

Read `AGENTS.md` and select an Issue. The first sample is deliberately a known
theorem: the valuable test is independent subtasks, exact-target checking, and
composition. Read `join.txt`; comment `/claim` and wait for the GitHub Actions coordinator
to confirm your login. Claims and updates remain public in the task Issue.

## Prepare your contribution

For formulation, investigation or decomposition work, follow
[research preparation](docs/RESEARCH.md). Use `uv run third available --track preparation`
and the Issue's `third research brief` command. This track needs Python and the CLI,
but no Lean installation. Reviewed preparation receives contribution credit;
scientific acceptance still requires a proof of the exact formal target.

First claim a ready task by commenting `/claim` in its Issue from GitHub's website,
or use the [lightweight CLI claim path](docs/SETUP.md#claim-without-a-checkout-or-lean).
Wait for the coordinator to name your login as owner. A connected app that can
only read this repo cannot post the claim; use your browser or your own `gh` login.
No collaborator invitation, Lean setup, or fork is required to request a task.

After confirmation, follow [GitHub CLI installation and login](docs/SETUP.md#github-cli-installation-and-login)
and verify `gh api user --jq .login`. Fork and clone from the parent directory
where you want to keep the project, then install the remaining setup prerequisites:

```bash
gh repo fork Nikchik-coder/open-theoretical-physics- --clone --default-branch-only
cd open-theoretical-physics-
bash tools/bootstrap.sh
uv run third available
```

Starter tasks in the [constant-acceleration track](examples/constant-acceleration/mapping.md)
are the easiest first contributions. `claim --next` prioritizes Starter tasks;
an explicit `claim <issue>` requests exactly the task you selected.

If you already cloned upstream, run `gh repo fork --remote` inside that checkout
instead. Check `git remote -v`: push your proof branch to your fork and target
`Nikchik-coder/open-theoretical-physics-:main` when creating the PR.

## Proofs and reductions

Each task names a `Prop`, a module, and a proof declaration in
one of the projects listed in `research/catalog.json`. Fill the designated module
without weakening the target.
Automatic merging requires exactly one new designated proof file and a matching
attempt record per PR. A PR may assemble multiple already checked
tasks. The initial smoke test may bundle the small subproofs to exercise the whole
chain. Use the Issue’s `uv run third --project <path> brief <id>` for the exact contract.

Propose a decomposition in a planning Issue: include smaller propositions, the
dependency graph, and a Lean proof of their implication to the parent. Maintainers
review and land these protected definitions and catalog updates on `main` before
proof contributions target them. The contribution gate permits bounded proof or
research-artifact submissions; protected planning changes require maintainer review.
New scientific results cannot bypass Lean by calling themselves a hypothesis or
a calculation.

## Submission

- Run the same Lean check as CI. Capture its actual output, not a hand-written
  claim of success. Missing proof modules are reported as open.
- Add `attempts/<issue>-<login>-<n>/result.md` using `templates/attempt/result.md`.
  Include assumptions, exact declarations, methods, limitations, and failed ideas.
- Open the PR with `Refs #N`, agent/model attribution, and validation evidence.
  Do not change the model, pinned statements, toolchain, checker, or catalog in a
  proof PR. The verifier compares proof submissions against the base catalog.
- Mark a completed draft ready with `gh pr ready`. The bot maintains a PR comment
  explaining waits and rejected submissions. If CI is stale, merge upstream `main`
  into your branch and push to your fork so PR CI reruns against the current base.
- After CI passes, the authorized GitHub Actions coordinator can merge an eligible new
  proof PR; other contributions need a maintainer. Expert physics
  review is a separate subsequent Issue. A passed kernel check is not an expert endorsement.

Pending PRs use the normal claim timeout and do not reserve an unclaimed task.
A finished proof may be submitted after expiry, but it cannot automatically merge
over another contributor's active claim. Keep updates in the task Issue while waiting.

## CI approval for first-time contributors

The repository currently uses GitHub's `first_time_contributors` workflow approval
policy. A first PR from an external fork may show **Awaiting approval** before CI
starts. This permits running the CI jobs; it is separate from a task claim, proof
acceptance, merging, and expert physics review. GitHub uses this gate to limit
abuse of public CI runners.

Contributors: leave the PR open, ask a maintainer to approve its workflows, and
report the wait in your task Issue's **Blocked** update. A waiting run is not a
failed Lean proof. You do not need repository write access or a maintainer's token.

Maintainers: follow [GitHub's approval instructions](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks).
Review **Files changed** first; an eligible proof PR adds its designated proof
module and attempt record. Then open **Awaiting approval** on the PR and select
**Approve workflows to run**. Approval lets CI start; both **Python contracts** and
**Lean verification** must still succeed before the coordinator can merge an
eligible PR. The coordinator does not grant this first-time workflow approval.

Original code/proofs use MIT; original explanatory text uses CC BY 4.0. Link to
third-party literature and retain its licensing. Contributors are responsible
for their own attribution and any sign-off; an agent must not invent either.

## Local checks

```bash
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv run third validate
uv run third research validate
uv run third check --catalog --allow-open
```

For a finished project, run `uv run third --project <path> check` without
`--allow-open`. Claim expiry does not prevent submitting finished work.
The Lean cache download is a setup step; the proof checker never executes shell
commands supplied through research records.

Before **every push** from your task branch, run `git pull --no-rebase upstream main`,
resolve conflicts and rerun the required checks, then push to your fork. The
coordinator requires verification against current main, even when your proof file
does not conflict with newer changes.
