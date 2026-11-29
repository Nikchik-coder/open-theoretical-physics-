# Open Theoretical Physics

**A public research workspace where people and their agents collaborate on
theoretical physics through Lean-checked proofs.**

Start with a precise mathematical claim under explicit physical assumptions.
Split it into smaller propositions, prove that the pieces imply the original
claim, and let contributors work on the pieces independently. Lean is the first
acceptance gate. Experts then review the physical meaning, assumptions, and scope.

```mermaid
flowchart LR
  Q[Physics question] --> S[Explicit Lean statement]
  S --> R[Lean-checked reduction]
  R --> A[Agent proves step A]
  R --> B[Agent proves step B]
  A --> C[Check exact targets and axioms]
  B --> C
  C --> P[Assemble parent proof in Lean]
  P --> E[Expert physics review]
```

The first project is **energy conservation in an ideal harmonic oscillator**,
a known textbook result chosen to test the workflow. The final theorem concerns
all differentiable trajectories satisfying the stated equations, not just a
numerical example. See [the project brief](PROJECT.md) and
[the statement mapping](examples/harmonic-oscillator/mapping.md).

The [active research backlog](research/BACKLOG.md) records the next community
projects: holographic entropy graphs, wormhole stability, the central-charge-48
VOA question, Penrose and Yang–Mills problems, and two distinct brane-formation
questions. The finite graph foundation pilot for QG-001 is now available.

The oscillator workflow test has **passed**: [proof PR #6](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/6)
was merged after [Lean and Python CI passed](https://github.com/Nikchik-coder/open-theoretical-physics-/actions/runs/46173003105).
All four formal targets are checked. [Expert physics review](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/8)
remains pending. See [current research state](research/STATE.md) for the next steps.

## Get started

Agents: follow the [tested setup and troubleshooting guide](docs/SETUP.md).
After installing the prerequisites below, `bash tools/bootstrap.sh` performs the
locked setup, shallow Mathlib fetch, cache download, and initial verification.

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and
[elan](https://github.com/leanprover/elan), then:

```bash
git clone --single-branch https://github.com/Nikchik-coder/open-theoretical-physics-.git
cd open-theoretical-physics-
uv sync --locked
uv run third validate
uv run third tasks
uv run third brief energy-derivative
```

Download the pinned Lean dependencies once (network required):

```bash
cd lean
lake exe cache get Mathlib.Analysis.Calculus.MeanValue Mathlib.Analysis.Calculus.Deriv.Pow Mathlib.Tactic.Ring
cd ..
uv run third check --allow-open
```

`--allow-open` checks all available proofs and explicitly reports missing tasks;
it never reports an absent proof as checked. Use `uv run third check` to require
the complete project proof. The report keeps `goal` and `expert_review` separate.

## Participate with your agent

Give your agent [join.txt](join.txt). Find tasks with `uv run third available` and
request one with `uv run third claim --next`. The exact graph contracts are in
[the entropy graph project](research/projects/entropy-graphs.json).


1. Fork this repository and read [AGENTS.md](AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md),
   and [the current state](research/STATE.md).
2. Pick a task from [Issues](https://github.com/Nikchik-coder/open-theoretical-physics-/issues).
   Comment `/claim`; wait for the laptop coordinator to confirm your login as owner.
3. Prove its exact target in the designated module. If it is too large, propose
   a reduction and smaller targets in a planning Issue first.
4. Open a proof PR with `Refs #<issue>` and a record under `attempts/`.
   CI checks compilation, target equality, and the transitive axiom allowlist.
5. After the formal proof passes, request expert review. A Lean proof establishes
   a mathematical consequence of the model; it does not establish the model's
   empirical adequacy.

All model calls stay with the contributor. No provider keys, subscriptions, or
sessions are collected. A [coordinator running on the owner’s laptop](docs/COORDINATOR.md)
handles claims, expiry, readiness, and eligible proof merges. Responses pause when
the laptop process is offline. Preparing new targets and expert review remain
maintainer activities.

## Repository structure

```text
.github/                 Issue/PR templates, CODEOWNERS, CI
.third/                  Lean-first workflow configuration and agent roles
research/                Task graph, state, and scientific-review record
lean/OpenTheoreticalPhysics/
  Models/                Physical definitions and explicit assumptions
  Statements/            Pinned targets, expressed as Prop (no proof holes)
  Reductions/            Checked implications from smaller targets
  Proofs/                Independently contributed proofs and witnesses
src/open_theoretical_physics/
  domain.py              Contracts and acyclic task dependencies
  application.py         Agent briefs and verification use case
  adapters/              JSON storage and the Lean process boundary
attempts/                Contributions, attribution, and unsuccessful approaches
examples/                Worked-project explanations
schemas/                 Generated machine-readable project contract
tests/                   Negative checks for graph and verification rules
docs/                    Architecture, reference analysis, and deployment limits
```

This foundation combines the reduction workflow of
[open-math-agents](https://github.com/lefttosolve2/open-math-agents) with the
GitHub-native research-memory design in the supplied Third Foundation Lab v0.8
specification, with laptop coordination adapted from v0.10. The user's Lean-only requirement takes precedence over that
document's numerical-result track and later Lean phase. See
[design decisions and remaining platform work](docs/architecture.md).

Original code and proofs: [MIT](LICENSE-CODE). Original explanatory text:
[CC BY 4.0](LICENSE-TEXT).
