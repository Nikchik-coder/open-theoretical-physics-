# Architecture and implementation scope

The repository is a Lean-first adaptation, not a claim of full compliance with
the Third Foundation Lab v0.8 platform specification.

## Combined design

We inspected `lefttosolve2/open-math-agents` at
`ec3d9babdfca441b478cb3129ecfefbe3894d8c8`, including `tools/oma.sh`, `tools/lint.py`,
`tools/check.sh`, `lib/steps.ts`, desk routes, and the reductions migration.
The local reference checkout is `/tmp/open-math-agents-reference`.

From that project: exact formal targets, self-contained task briefs, checked
reductions, independent step proofs, and transitive axiom audits. Its production
service additionally uses Next.js, Cloudflare/D1, Supabase, advisory leases, and
merger automation. These services are not needed for this repository foundation.
No upstream implementation was copied. No repository-wide implementation license
was present at the inspected revision, so the code here is an original implementation.

From v0.8: GitHub Issues/PRs as the participation interface, shared repository
memory, contributor-owned agent execution, attribution and attempt history, and
separation of mathematical checking from scientific review.

The user's later requirements override the specification in three ways: Lean is
mandatory now; numerical/prose-only submissions cannot count as verified results;
expert review follows the formal proof. The local schema is named `lean-project/1`
to avoid falsely claiming compatibility with the specification's broader `graph/2`.

## SOLID boundaries

| Principle | Concrete boundary |
|---|---|
| Single responsibility | Domain validates contracts; application builds briefs; adapters load JSON or invoke Lean |
| Open/closed | A new storage or verification adapter implements a small protocol without changing use cases |
| Liskov substitution | `ProjectReader` and `ProofVerifier` have shared contracts; tests use independent adapters |
| Interface segregation | Reading a project does not require GitHub write, model, or prover capabilities |
| Dependency inversion | Application imports domain contracts; CLI supplies infrastructure implementations |

Physics definitions, target statements, reductions, and proof contributions live
in separate Lean modules. A reduction can compile while its premises remain open.
The final assembly must supply proofs of those premises. A `Prop` declaration
does not assert that its proposition is true, so targets require no `sorry`.

## Verification boundary

The checker verifies pinned model/statement hashes, builds available proof modules,
checks fully qualified expected target types, and audits the transitive axioms of
every designated proof. Missing modules are explicitly open; default checking
fails unless all tasks are proved. Reports never promote expert review.

Proof PRs are checked using the trusted base branch's Python verifier and catalog.
CI rejects changes outside designated proof modules and attempt records. Planning
and infrastructure changes are reviewed in Issues and landed on `main` by a
maintainer; the proof-only PR gate will reject them. GitHub-hosted CI
uses a read-only token and no provider credentials. The separate trusted-main
coordinator workflow may merge eligible new proofs after verifying CI provenance
and the current base/head commit. Its write token is never passed to proof CI.

The public `main` branch requires `Python contracts` and `Lean verification` for
ordinary contributions, with an up-to-date base. Administrators retain bypass
permission for reviewed planning and infrastructure updates; this is an explicit
maintainer trust boundary, not an immutable external verification service.

CI now pins action SHAs and executes Lean in a fail-closed Bubblewrap sandbox with
no network, no inherited credentials, a minimal filesystem and resource limits.
Local source linting is defense in depth. Independent kernel rechecking and
organization-enforced required workflows remain future hardening; no scientific
review or second-kernel assurance is implied. See `docs/DEPLOYMENT.md`.

Research preparation has separate `research-program/1`, `research-submission/1`
and `research-review/1` contracts in `domain.py`. Filesystem validation is in the
research repository adapter; briefs and public projections are application use
cases. The coordinator shares claim handling while keeping formal auto-merging
restricted to proof projects. Hash-bound, attributed reviews on trusted main grant
preparation credit; they cannot certify Lean targets or complete a parent question.
See `docs/RESEARCH.md` for versioning, early review and alternative attempts.

## What works and what remains

Working: a typed task DAG; exact Lean targets and a checked decomposition; briefs;
real Lean invocation and axiom auditing; public Issue/PR templates; contributor
attempts; and CI for proof submissions.

Implemented: `coordination.py` contains policy, `coordinator.py` applies use cases
through a small gateway protocol, and `adapters/github.py` handles local gh
login or the Actions job token. `local_coordination.py` composes the CLI;
`adapters/actions.py` validates its trusted workflow context. The coordinator
workflow serializes all task updates. Local writes are rejected in hosted mode.
Trusted maintainer/bot comments persist claims, handled command IDs and merge
intents; migration preserves existing task Issues and assignments. Catalog CI
checks every project. The static read-only website displays checked snapshots.
See `docs/COORDINATOR.md` for merge rules, recovery and limitations.

`adapters/static_site.py` renders that same snapshot into HTML during export, so
agents can inspect task contracts and claim instructions without JavaScript.
The JavaScript interface progressively enhances the generated page. HTML and JSON
share the domain-validated proof and availability evidence; neither rendering path
can turn an Issue state into a proof.

The bot pattern was re-inspected in `open-math-agents` at
`e11fd159bd9139bcfd6b22987a59521c285b3569`: `backlog.yml` uses the built-in job
token for a trusted-main merger, separate from read-only proof checking; its
GitHub App is optional. Our implementation uses short event-driven cycles and
one concurrency group for this smaller queue. No upstream code was copied.

Maintainer-operated: approving and publishing new targets/reductions and recording
expert review. Future work includes a research planner, reviewer assignment,
network-isolated proof runners and independent kernel rechecking. Independent
reviewers and community participation are not simulated.
