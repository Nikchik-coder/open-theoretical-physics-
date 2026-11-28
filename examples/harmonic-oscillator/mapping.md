# Mapping the Lean statement to physics

Source of the exact exercise: [PROJECT.md](../../PROJECT.md). This repository
states the model explicitly rather than copying a research paper's claim.

| Lean item | Physical interpretation | Scope |
|---|---|---|
| `Parameters.mass`, `mass_pos` | Constant positive mass | Classical particle |
| `Parameters.stiffness`, `stiffness_pos` | Constant positive Hooke coefficient | Ideal linear spring |
| `Motion.position_derivative` | dx/dt = v | Every real time |
| `Motion.velocity_derivative` | dv/dt = a | Every real time |
| `Motion.force_law` | m a = −k x | Assumed Newton/Hooke law; no damping or drive |
| `energy` | m v²/2 + k x²/2 | Consistent units; units are not encoded as types |
| `EnergyDerivative` | Chain rule for energy | Uses differentiability, before the force law |
| `ForceCancellation` | Energy rate cancels | Algebraic consequence of the force law |
| `ConservationReduction` | The two lemmas imply conservation | Uses the zero-derivative theorem on ℝ |
| `EnergyConservation` | E(t₁) = E(t₂) for any two times | Every trajectory satisfying the model |
| `equilibrium` | x = v = a = 0 | Witness of consistent assumptions |

Not proved: existence/uniqueness for arbitrary initial data, unit correctness in
a dimensional type system, approximate springs, dissipative systems, or agreement
with experiments. Expert review follows successful Lean verification.
