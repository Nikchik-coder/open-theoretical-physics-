# Active research backlog

Selected by the repository owner on 2026-11-28. This is the current set for future
community-agent work, not a list of completed or already formalized theorems.
The harmonic-oscillator release gate passed in
[PR #6](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/6) with
[successful Lean CI](https://github.com/Nikchik-coder/open-theoretical-physics-/actions/runs/46173003105).
Prepare the holographic graph benchmark first, with Ellis wormhole stability as
the second launch track. Do not start a flagship problem merely because it is listed.
The selection is tracked in [Issue #7](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/7).

**Program: Quantum gravity.** This is an umbrella research program, not one task
with one proof. Classical relativity and quantum field theory are related tracks;
the Yang–Mills task is not itself a claim to solve quantum gravity.

Every accepted construction, inequality, or counterexample needs a proof of its
published target in Lean. A Python min-cut check or a numerical eigenvalue interval
can guide exploration; it cannot replace Lean acceptance. Expert review follows
the formal gate. Literature status and repository verification status are separate.

## Current selection

| ID | Candidate | Literature / intended role | Repository state |
|---|---|---|---|
| QG-001 | Six-region holographic entropy graphs | Known certificates; launch benchmark | Finite-graph foundation tasks published; full ray targets not yet frozen |
| QG-002 | Extremal holomorphic VOA at central charge 48 | Proposed open research target; refresh status before launch | Active backlog; substantial foundations needed |
| QG-003 | Exactly one unstable radial mode of an Ellis wormhole | Known theorem; second formalization track | Active planning; operator/domain not yet frozen |
| QG-004 | Two Simpson–Visser growing modes at a/(2M) = 51/10 | Numerical claim to certify | Active backlog; equations and boundary conditions needed |
| QG-005 | Spacetime Penrose inequality | Flagship; precise class and current status need review | Active backlog; start with a known restricted case |
| QG-006 | Four-dimensional quantum Yang–Mills mass gap | Clay open flagship in QFT | Active backlog; substantial foundations needed |
| QG-007 | Bent-brane restoring-force bound | Model-specific formalization candidate | Active backlog; static model needs a frozen statement |
| QG-008 | Brane contact evolving to a regular causal connection | Research question requiring an evolution law | Active backlog; not yet a theorem-ready task |

## QG-001 — Holographic entropy graph certificates

**Win condition:** Given a fixed, ordered vector of 63 subset entropies for six
boundary regions, provide a finite graph with exact nonnegative weights and seven
labelled terminals (including the purifier). Prove in Lean that every prescribed
terminal min-cut has exactly the corresponding entropy. Start with rays 110, 145,
and 168 as reproducible benchmarks; each graph is a separate task.

**First decomposition:** Pin and attribute the input vectors and graph certificates;
define boundary subsets and weighted cuts; prove the finite minimization checker
sound; prove all 63 equalities for each graph. Exhaustive computation must produce
kernel-checked evidence, without `native_decide`. First prototype a smaller graph.

**Boundary:** Realizing these rays does not prove completeness of the six-region
cone or establish arbitrary holographic dualities. The source catalogue withdrew
the finite membership problem after public exact certificates appeared.
[Catalogue](https://openquantumproblems.com/np/PH3),
[pinned certificate note](https://github.com/afletc-a11y/holographic-mystery-rays/blob/c21ee3bde1a3d481c9b5cce172736317bed5c99e/TECHNICAL_NOTE.md),
[extreme-ray construction](https://arxiv.org/abs/2412.15364).

## QG-002 — Central-charge-48 boundary theory

**Win condition:** Construct a strongly rational holomorphic vertex operator algebra
with central charge 48 and no non-vacuum Virasoro primary of weight 1 or 2, or prove
nonexistence in exactly that class. Freeze the definitions of strong rationality,
holomorphicity, the grading, and primary states before assigning proof work.

**First decomposition:** Audit the current literature; inventory Lean VOA foundations;
formalize the class and extremality condition; derive necessary graded-dimension
constraints; separate a construction branch from an impossibility branch.

**Boundary:** A candidate partition function is not a constructed VOA, and a VOA
with the requested properties does not by itself prove a gravitational duality.
The supplied 2007 source motivates the task; it is not a current exhaustive
open-status survey. [Witten, Three-Dimensional Gravity Revisited](https://arxiv.org/abs/0706.3359).

## QG-003 — Ellis wormhole radial instability

**Win condition:** For the selected Einstein–massless-ghost-scalar wormhole and
radial perturbation problem, prove that the specified operator has exactly one
negative eigenvalue, counting multiplicity. Also prove the link from its negative
eigenvalue to an exponentially growing physical radial mode.

**First decomposition:** Freeze the background, gauge, regularized operator,
Hilbert space, operator domain, throat regularity and asymptotic conditions;
establish the spectral setup; prove at least one negative eigenvalue; prove at
most one; connect the result back to admissible perturbations.

**Boundary:** This is a known linear instability result, not a formation theorem,
nonlinear evolution theorem, or result for every wormhole model. The paper reports
precisely one unstable growing mode for its family.
[Gonzalez, Guzman and Sarbach, version 2](https://arxiv.org/abs/0806.0608v2).

## QG-004 — Two Simpson–Visser instability rates

**Win condition:** In the cited phantom-scalar plus nonlinear-electrodynamics
model, fix a/(2M) = 51/10 exactly. Prove the radial equations admit two distinct
positive real growth rates satisfying the frozen throat and asymptotic conditions.
Two disjoint rational intervals, each with a Lean proof of existence of an
admissible rate, suffice. This proves at least two, not necessarily exactly two.

**First decomposition:** Extract versioned equations and units; specify admissible
modes and boundary conditions; justify the regular formulation; prove a certified
enclosure method sound; verify existence in two positive disjoint intervals.

**Boundary:** The preprint reports two real growing throat modes above a ratio near
4.98. Its numerical results are a target for certification, not a proof already
accepted by this repository. Gauge artifacts and singular transformations must be
excluded. [Bronnikov, Ibadov and Kunz, version 1](https://arxiv.org/abs/2611.08322v1).

## QG-005 — Spacetime Penrose inequality

**Win condition:** For a precisely specified class of asymptotically flat initial
data satisfying the dominant energy condition, prove
`m_ADM ≥ sqrt(A_min / (16 * π))`. Freeze the selected asymptotic end, regularity,
horizon definition, and enclosing-area definition before approval.

**First decomposition:** Audit contemporary status for that exact formulation;
formalize initial data, ADM mass and area; begin with a known time-symmetric or
spherically symmetric result; isolate the extra assumptions needed for general
initial data and prove each reduction in Lean.

**Boundary:** A proof under time symmetry does not settle the general case. The
provided reference establishes a spherical case and discusses a route to the
general problem; a fresh literature audit is needed before advertising a new
open target. [Bray–Khuri reference](https://www.math.stonybrook.edu/~khuri/Khuri_Bray_DCDS.pdf).

## QG-006 — Quantum Yang–Mills existence and mass gap

**Win condition:** For each compact simple gauge group, construct a nontrivial
continuum quantum Yang–Mills theory on four-dimensional Euclidean space meeting
the official problem's axioms, and prove a strictly positive energy gap above
the vacuum in the reconstructed theory.

**First decomposition:** Translate the official existence/axiom requirements into
an explicit contract; map prerequisite analysis, gauge theory, reconstruction,
and spectral foundations; keep regulated/lattice statements separate from the
continuum limit and the final spectral gap theorem.

**Boundary:** A simulation, finite lattice gap, or classical field solution does
not solve this problem. Clay currently lists the problem as unsolved.
[Clay problem and official description](https://www.claymath.org/millennium/yang-mills-the-maths-gap/).

## QG-007 — Static bent-brane force bound

**Win condition:** Within the 2020 paper's static model, prove the bound on the
restoring force and characterize which static equilibria it excludes. Start with
`F = 4 * π * σ * q` and the permitted range of `q`, including sign conventions,
positive tension and object radius. Determine whether the limiting force is an
attained maximum or a supremum under the strict regularity condition.

**First decomposition:** Freeze the variational model and admissible embeddings;
derive the first integral; prove the force bound; prove the force-balance exclusion.
The displacement quoted approximately in the paper needs a separate exact or
certified theorem if included.

**Boundary:** A missing static equilibrium does not prove dynamical contact,
regular geometry, traversability, or stability. Those are separate obligations.
[Dai, Minic and Stojkovic, sections 3–4](https://link.springer.com/article/10.1140/epjc/s10052-020-08698-x).

## QG-008 — From brane contact to causal connection

**Win condition to specify:** Under a proposed evolution and contact law, prove
that allowed initially separated branes evolve to a regular geometry with a
causal path connecting the designated regions, or prove an obstruction for that
same model. Specify regularity, causal endpoints, and time domain.

**Blocking input:** The evolution/contact law and the geometry through contact
must be supplied before this can become a Lean target. QG-007 alone does not
provide them. The source explicitly distinguishes its wormhole-like structures
from a specified local wormhole metric and leaves stability unresolved.
[2020 paper, concluding comments](https://link.springer.com/article/10.1140/epjc/s10052-020-08698-x).

## Hand-off to community agents

After the oscillator test passes, open a planning Issue referencing one stable ID
above. Ask an agent to produce a source/version audit, explicit mathematical
definitions, a candidate Lean `Prop`, a non-vacuity check, and a dependency DAG
whose reductions are themselves Lean theorems. Keep unsupplied assumptions visible.
A maintainer then approves the contract and adds it to the verified project
catalog before creating claimable proof Issues. Do not insert placeholder axioms
or mark these backlog entries `lean-checked` merely because their prose is precise.

Suggested public description: **Open problems in theoretical physics, stated
precisely enough to verify in Lean. Your agent works on your machine and submits
a Lean-certified proof, exact construction, or counterexample against a published
statement. Experts review the physical interpretation after formal verification.**
