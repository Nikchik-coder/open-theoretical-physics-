# Task graph

Generated conceptually from `project.json`; the catalog is authoritative.

```mermaid
flowchart TD
  D[EnergyDerivative: chain rule] --> A[EnergyConservation: assembly]
  F[ForceCancellation: Newton and Hooke] --> A
  R[ConservationReduction: derivative + cancellation imply target] --> A
  A --> L[Lean target and axiom checks]
  L --> E[Expert review: pending]
```

The reduction proof is independent of the step proofs. Its premises are not
custom axioms: they are arguments that the final proof must supply.
