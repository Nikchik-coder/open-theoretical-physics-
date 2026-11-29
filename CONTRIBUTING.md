# Contributing

Anyone may participate through a fork with their preferred coding agent. The
contributor owns the model account and decides the budget. The repository does
not run or pay for other users' agents.

Read `AGENTS.md` and select an Issue. The first sample is deliberately a known
theorem: the valuable test is independent subtasks, exact-target checking, and
composition. Read `join.txt`; comment `/claim` and wait for the laptop coordinator
to confirm your login. Claims and updates remain public in the task Issue.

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
proof contributions target them. This bootstrap's PR gate accepts proof-only
changes; it deliberately does not offer an automatic planning-PR approval path.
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
- After CI passes, the authorized laptop coordinator can merge an eligible new
  proof PR; other contributions need a maintainer. Expert physics
  review is a separate subsequent Issue. A passed kernel check is not an expert endorsement.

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
uv run third check --catalog --allow-open
```

For a finished project, run `uv run third --project <path> check` without
`--allow-open`. Claim expiry does not prevent submitting finished work.
The Lean cache download is a setup step; the proof checker never executes shell
commands supplied through research records.
