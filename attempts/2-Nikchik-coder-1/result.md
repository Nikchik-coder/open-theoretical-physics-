# Harmonic-oscillator workflow exercise

Refs #1, #2, #3, #4, #5.

Contributor account: Nikchik-coder. Agent: Codex (GPT-6 family; exact model
identifier and metered usage were not recorded). This is one agent-assisted
contribution, not evidence of multiple independent researchers or expert review.

## Result and method

The two leaf proofs and final assembly establish the approved `EnergyConservation`
proposition. The energy derivative uses Mathlib differentiation and ring
normalization. The force-law lemma cancels kinetic and potential energy rates.
The existing reduction turns zero derivative on the real line into equality at
any two real times. Assembly supplies both leaf proofs to that reduction.

Only the three designated proof modules and this attempt record are changed.
The model, physical assumptions, statements, reduction, dependency pins, checker,
and task catalog are unchanged.

## Validation

`uv run third check` passed with Lean 4.24.0 and the pinned Mathlib revision.
All four exact targets and transitive axiom reports passed; no tasks remain open.
The local negative integration checks also rejected (1) a compiling proof of
`True` substituted for the derivative target and (2) a proof containing `sorry`.
The GitHub PR check is separate evidence; use its actual completed run status.

The checked foundation had passed GitHub Actions before this contribution:
https://github.com/Nikchik-coder/open-theoretical-physics-/actions/runs/46172719783

## Failed attempts and setup lessons

An initial differentiation proof used `simp only` where no simplification was
possible; another used an unnecessary `<;>` rejected by the warning-as-error
linter. The final proof uses `convert` then `ring`. No unfinished proof or added
axiom was used to repair it. Dependency-fetch and environment lessons are in
`docs/SETUP.md`.

## Physical scope

A known result for globally differentiable trajectories with constant positive
mass/stiffness satisfying the ideal Newton–Hooke equation. It assumes a trajectory;
it does not establish arbitrary-initial-data existence, damping/driving models,
empirical adequacy, or any quantum-gravity claim. The equilibrium witness provides
one consistent motion. Expert physics review remains pending.

## Actual local verifier output

```json
{
  "schema_version": "lean-check/1",
  "project": "harmonic-oscillator",
  "toolchain": "leanprover/lean4:v4.24.0",
  "tasks": [
    {
      "task": "energy-derivative",
      "target": "OpenTheoreticalPhysics.HarmonicOscillator.EnergyDerivative",
      "declaration": "OpenTheoreticalPhysics.HarmonicOscillator.energy_hasDerivAt",
      "axioms": [
        "Classical.choice",
        "Quot.sound",
        "propext"
      ],
      "status": "lean-checked"
    },
    {
      "task": "force-cancellation",
      "target": "OpenTheoreticalPhysics.HarmonicOscillator.ForceCancellation",
      "declaration": "OpenTheoreticalPhysics.HarmonicOscillator.energy_rate_eq_zero",
      "axioms": [
        "Classical.choice",
        "Quot.sound",
        "propext"
      ],
      "status": "lean-checked"
    },
    {
      "task": "conservation-reduction",
      "target": "OpenTheoreticalPhysics.HarmonicOscillator.ConservationReduction",
      "declaration": "OpenTheoreticalPhysics.HarmonicOscillator.conservation_of_steps",
      "axioms": [
        "Classical.choice",
        "Quot.sound",
        "propext"
      ],
      "status": "lean-checked"
    },
    {
      "task": "energy-conservation",
      "target": "OpenTheoreticalPhysics.HarmonicOscillator.EnergyConservation",
      "declaration": "OpenTheoreticalPhysics.HarmonicOscillator.energy_conserved",
      "axioms": [
        "Classical.choice",
        "Quot.sound",
        "propext"
      ],
      "status": "lean-checked"
    }
  ],
  "open_tasks": [],
  "goal": "lean-checked",
  "expert_review": "pending",
  "scope": "Exact targets under listed assumptions; no empirical verdict."
}
```
