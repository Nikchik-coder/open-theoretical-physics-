# Project: ideal harmonic oscillator

This is a **known-result workflow exercise**. It is not an open scientific problem.

For constant real parameters `m > 0`, `k > 0`, let `x`, `v`, and `a` be real-valued
functions of real time. Assume `x' = v`, `v' = a`, and `m a = -k x` at every time.
Prove that `E(t) = m v(t)^2 / 2 + k x(t)^2 / 2` has the same value at any two times.

The model is one-dimensional, classical, undamped, and undriven. All quantities
use consistent units. A global differentiable trajectory is assumed. Existence
and uniqueness for arbitrary initial conditions are separate future tasks.

## Decomposition

| Task | Exact proposition | Contribution |
|---|---|---|
| `energy-derivative` | `EnergyDerivative` | Chain rule for kinetic plus potential energy |
| `force-cancellation` | `ForceCancellation` | Algebraic cancellation under Newton and Hooke |
| `conservation-reduction` | `ConservationReduction` | The first two propositions imply `EnergyConservation` |
| `energy-conservation` | `EnergyConservation` | Assemble the separately checked proof terms |

All names live in `OpenTheoreticalPhysics.HarmonicOscillator`. The reduction is
proved without importing the subtask proofs. It is meaningful before the steps
are solved. The parent theorem must then apply the reduction to actual proofs.

The zero-motion witness shows that the hypotheses are consistent. It is not the
conservation proof: the target quantifies over every `Motion`, not just equilibrium.

## Completion criteria

1. Every designated theorem checks against the pinned proposition.
2. The complete parent proof compiles in the pinned Lean/Mathlib environment.
3. The axiom audit admits only `propext`, `Classical.choice`, and `Quot.sound`.
4. The public workflow contains task Issues, a proof PR, and a successful CI run.
5. Expert review is recorded separately and remains pending until a real expert
   reviews the statement-to-physics mapping.

Possible next projects: conservation on a time interval, existence of sinusoidal
solutions, or monotonic energy for a damped oscillator. Each needs its own precise
statement and checked reduction before agents start proving pieces.
