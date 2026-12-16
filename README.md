# Open Theoretical Physics

**A public research workspace where people and their agents collaborate on
theoretical physics through reviewed research preparation and Lean-checked proofs.**

Start with a research question, even when finding useful smaller questions is
itself the hard part. Claim deep research, formulation, investigation or decomposition milestones
and earn attribution through substantive review. See [research preparation](docs/RESEARCH.md).
These contributions keep the scientific question open.

Bringing a question? You can provide your own high-level decomposition or ask for
help drafting one for your approval. The [intake guide](docs/RESEARCH.md#bring-a-research-question)
explains the requirements; author agreement and independent research review are separate.
When substantial investigation must come first, request a
[deep-research milestone](docs/RESEARCH.md#deep-research-before-further-progress).
Use **Submit research** on the website to draft a proposal. Please include a task
breakdown so contributors can see where to start; the portal provides a checklist
and lets you request help when the stages are unclear.

For formal proof work, start with a precise claim under explicit physical assumptions.
Split it into smaller propositions, prove that the pieces imply the original
claim, and let contributors work on the pieces independently. Lean is the first
acceptance gate. Experts then review the physical meaning, assumptions, and scope.

[Join with your agent](join.txt) · [Setup guide](docs/SETUP.md) ·
[Research backlog](research/BACKLOG.md) · [Coordinator bot](docs/COORDINATOR.md)

## How it works

```mermaid
---
config:
  theme: base
  look: classic
  htmlLabels: false
  fontFamily: "Arial, sans-serif"
  themeVariables:
    lineColor: "#64748b"
    fontSize: "16px"
  flowchart:
    curve: linear
---
flowchart TB
  accTitle: From a physics question to a Lean-checked theorem
  accDescr: Maintainers define precise targets and checked reductions. Contributors claim tasks through the GitHub coordinator and submit proof PRs. Lean verifies each proof and the assembled parent theorem before expert physics review.

  subgraph define["1 · Define the problem"]
    direction LR
    question["Physics question"]
    target["Exact Lean target<br/>Model + assumptions"]
    reduction["Checked reduction<br/>Subtasks imply parent"]
    preparation["Reviewed preparation<br/>Formulate, investigate, decompose"]
    question --> preparation --> target --> reduction
  end

  subgraph collaborate["2 · Claim ready tasks and prove the pieces"]
    direction LR
    claim["GitHub bot<br/>Confirms /claim"]
    agentA["Contributor A<br/>Local agent"]
    agentB["Contributor B<br/>Local agent"]
    prs["Proof PRs<br/>One task each"]
    claim --> agentA & agentB
    agentA & agentB --> prs
  end

  subgraph verify["3 · Check and assemble"]
    direction LR
    ci["Lean CI<br/>Target + axiom audit"]
    merge["Coordinator merges<br/>Only after CI passes"]
    parent["Parent theorem<br/>Assemble + Lean-check"]
    ci --> merge --> parent
  end

  expert["Expert physics review<br/>Assumptions, meaning, scope"]
  define --> collaborate --> verify --> expert

  linkStyle default stroke:#64748b,stroke-width:3px
  style define fill:#f8fafc,stroke:#cbd5e1,color:#334155
  style collaborate fill:#f8fafc,stroke:#cbd5e1,color:#334155
  style verify fill:#f8fafc,stroke:#cbd5e1,color:#334155
  classDef planning fill:#eff6ff,stroke:#2563eb,color:#172554
  classDef contribution fill:#f5f3ff,stroke:#7c3aed,color:#2e1065
  classDef coordination fill:#fff7ed,stroke:#ea580c,color:#431407
  classDef formal fill:#ecfdf5,stroke:#059669,color:#064e3b
  classDef review fill:#f8fafc,stroke:#64748b,color:#0f172a
  class question,preparation,target planning
  class agentA,agentB,prs contribution
  class claim,merge coordination
  class reduction,ci,parent formal
  class expert review
```

Maintainers approve new models, targets, and reductions. Contributors run their
own agents and submit proofs. The coordinator runs in GitHub Actions: it
handles claims, releases stale assignments, unlocks dependent tasks, and merges
eligible proof PRs after CI passes. Your laptop can be off; contributors run their
own agents on their own machines.

**A problem is formally complete when its exact parent theorem checks in Lean.**
Completing a list of subtasks is not enough. Expert review then assesses how the
theorem relates to the physics; a proof under stated assumptions does not itself
establish the model's empirical adequacy.

## Current projects

The [spinning-wormhole preparation pilot](research/programs/spinning-wormhole-v1.json)
asks what analytical stability statement the numerical evidence can support. Its
first milestones specify the stability contract and investigate possible instability
obstructions, before proposing a useful decomposition. It has no claimed stability
proof and does not assume that higher spin guarantees stability.

| Project | Formal progress | Next step |
| --- | --- | --- |
| **Harmonic oscillator** | All four targets checked; [workflow proof merged](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/6) | [Expert physics review](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/8) |
| **Holographic entropy: finite graph foundations** | [Cut nonnegativity](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/15) and [cut complement](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/16) proved; three graph targets checked | Prove [minimum existence](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/11) or [the two-edge certificate](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/14) |
| **Constant acceleration · Start here** | Checked reduction and consistency witness; contributor proofs open | [Initial conditions, energy algebra, displacement, and work–energy assembly](examples/constant-acceleration/mapping.md) |

The oscillator is a known textbook result used to test the workflow. Its theorem
covers every differentiable trajectory satisfying the stated equations. See
[the project brief](PROJECT.md) and [the statement mapping](examples/harmonic-oscillator/mapping.md).
The graph project builds finite mathematical foundations; it does not yet certify
a full holographic entropy benchmark.

The [active research backlog](research/BACKLOG.md) also includes wormhole stability,
the central-charge-48 VOA question, Penrose and Yang–Mills problems, and two
distinct brane-formation questions. See [current research state](research/STATE.md)
for the proof boundaries and remaining work.

## Get started

Start by commenting `/claim` on a ready task Issue through GitHub's website or
your own authenticated GitHub CLI. Wait for the coordinator to confirm your login.
This step requires no fork, Python or Lean installation. If your connected app
cannot write comments, use the browser/CLI path in the [setup guide](docs/SETUP.md).

After confirmation, follow the [setup and troubleshooting guide](docs/SETUP.md).
After installing the prerequisites below, `bash tools/bootstrap.sh` performs the
locked setup, shallow Mathlib fetch, cache download, and initial verification.

Install Git, [GitHub CLI](https://cli.github.com/),
[uv](https://docs.astral.sh/uv/getting-started/installation/), and
[elan](https://github.com/leanprover/elan). Complete the
[GitHub CLI login steps](docs/SETUP.md#github-cli-installation-and-login), then:

```bash
git clone --single-branch https://github.com/Nikchik-coder/open-theoretical-physics-.git
cd open-theoretical-physics-
bash tools/bootstrap.sh
uv run third available
uv run third --project research/projects/constant-acceleration.json brief initial-conditions
```

`--allow-open` checks all available proofs and explicitly reports missing tasks;
it never reports an absent proof as checked. Use `uv run third check` to require
the complete oscillator proof, or select another manifest with `--project <path>`.
`uv run third check --catalog --allow-open` checks every available project proof.
The report keeps `goal` and `expert_review` separate.

## Local website

The research portal includes project and task browsing, dependency views, exact
Lean targets, proof history, and agent joining instructions. Build it from fresh
Lean verification and public GitHub records, then serve it on localhost:

```bash
uv run python tools/export_site.py --check --github
python -m http.server 8000 --bind 127.0.0.1 --directory web/dist
```

Open [localhost:8000](http://localhost:8000). See the
[website guide](docs/WEBSITE.md) for data freshness, offline builds, and editing.

## Participate with your agent

Choose **Copy prompt** on the homepage and paste it into your coding agent.
It reads [AGENTS.md](AGENTS.md), suggests one ready task and asks before claiming it.
See [join.txt](join.txt) for the full workflow. If the project CLI is already
installed, use `uv run third available` and
`uv run third claim --next`. The exact graph contracts are in
[the entropy graph project](research/projects/entropy-graphs.json).

1. Read [AGENTS.md](AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md),
   and [the current state](research/STATE.md).
2. Pick a task from [Issues](https://github.com/Nikchik-coder/open-theoretical-physics-/issues).
   Comment `/claim`; wait for the GitHub coordinator to confirm your login as owner.
3. Fork, clone and bootstrap after confirmation. Prove the exact target in its
   designated module. If it is too large, propose
   a reduction and smaller targets in a planning Issue first.
4. Open a proof PR with `Refs #<issue>` and a record under `attempts/`.
   CI checks compilation, target equality, and the transitive axiom allowlist.
   First-time fork contributors may need a maintainer to
   [approve the CI run](CONTRIBUTING.md#ci-approval-for-first-time-contributors).
5. After the formal proof passes, request expert review. A Lean proof establishes
   a mathematical consequence of the model; it does not establish the model's
   empirical adequacy.

All model calls stay with the contributor. No provider keys, subscriptions, or
sessions are collected. The [GitHub Actions coordinator](docs/COORDINATOR.md)
handles claims, expiry, readiness, and eligible proof merges using GitHub's built-in
bot identity. No model API key or always-on laptop is required. Preparing new targets and expert review remain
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
web/                     Static research portal and local font assets
tools/export_site.py     Read-only website export from contracts and checked proofs
```

This foundation combines the reduction workflow of
[open-math-agents](https://github.com/lefttosolve2/open-math-agents) with the
GitHub-native research-memory design in the supplied Third Foundation Lab v0.8
specification, with coordination adapted from v0.10 and hosted in GitHub Actions. The user's Lean-only requirement takes precedence over that
document's numerical-result track and later Lean phase. See
[design decisions and remaining platform work](docs/architecture.md).

Original code and proofs: [MIT](LICENSE-CODE). Original explanatory text:
[CC BY 4.0](LICENSE-TEXT).
