# Attempt: initial-conditions

Task Issue: https://github.com/Nikchik-coder/open-theoretical-physics-/issues/18
Contributor: IlyaCheh1
Agent and model: Grok Bot; exact model identifier and metered usage were not available.
Outcome: proved

## Exact target and assumptions

Proposition: `OpenTheoreticalPhysics.ConstantAcceleration.InitialConditions`

```lean
∀ p : Parameters, position p 0 = p.initialPosition ∧ velocity p 0 = p.initialVelocity
```

Proof declaration: `OpenTheoreticalPhysics.ConstantAcceleration.initial_conditions`
Module: `OpenTheoreticalPhysics.Proofs.ConstantAcceleration.InitialConditions`

Physical assumptions, unchanged from the catalog:

- positive-constant-mass: a constant positive real mass in consistent units (`Parameters`).
- prescribed-trajectory: position is `x0 + v0*t + a*t^2/2` and velocity is `v0 + a*t` for all real times; these polynomials are prescribed, not derived from differential equations.
- defined-force-and-energy: force is mass times acceleration; kinetic energy is mass times squared velocity divided by two. This task does not use force or energy.

## Method and files

Unfold `position` and `velocity`, then `simp` at `t = 0`. No additional lemmas or Mathlib tactic imports were required. The only new source file is `lean/OpenTheoreticalPhysics/Proofs/ConstantAcceleration/InitialConditions.lean`. Pinned models, statements, toolchain, lockfiles, and existing proofs were not changed.

## Verification

Command: `uv run third check --catalog --allow-open`

Run after writing the proof module, from `/Users/gff/open-theoretical-physics-` on macOS, with the pinned Lean 4.24.0 toolchain selected by `lean/lean-toolchain`. Exit code 0. The constant-acceleration project reported `initial-conditions` and `work-energy-reduction` as `lean-checked`. Remaining open targets in that project: `energy-scaling`, `displacement-formula`, `velocity-square`, `work-energy`. The harmonic-oscillator project stayed `lean-checked`; the entropy-graphs parent remains open (`minimum-exists`, `boundary-symmetry`, `two-edge-certificate`).

The checker reports `head_sha: local` and `pull_request: 0` for this working-tree run. GitHub CI is a subsequent check, not assumed here.

Actual catalog-check output:

```json
{
  "schema_version": "catalog-check/1",
  "head_sha": "local",
  "base_sha": "local",
  "pull_request": 0,
  "projects": [
    {
      "schema_version": "lean-check/1",
      "project": "constant-acceleration",
      "toolchain": "leanprover/lean4:v4.24.0",
      "tasks": [
        {
          "task": "initial-conditions",
          "target": "OpenTheoreticalPhysics.ConstantAcceleration.InitialConditions",
          "declaration": "OpenTheoreticalPhysics.ConstantAcceleration.initial_conditions",
          "axioms": [
            "Classical.choice",
            "Quot.sound",
            "propext"
          ],
          "status": "lean-checked"
        },
        {
          "task": "work-energy-reduction",
          "target": "OpenTheoreticalPhysics.ConstantAcceleration.WorkEnergyReduction",
          "declaration": "OpenTheoreticalPhysics.ConstantAcceleration.work_energy_of_steps",
          "axioms": [
            "Classical.choice",
            "Quot.sound",
            "propext"
          ],
          "status": "lean-checked"
        }
      ],
      "open_tasks": [
        "energy-scaling",
        "displacement-formula",
        "velocity-square",
        "work-energy"
      ],
      "goal": "open",
      "expert_review": "pending",
      "scope": "Exact targets under listed assumptions; no empirical verdict."
    }
  ]
}
```

The full catalog output also includes the already-checked harmonic-oscillator and entropy-graphs tasks; they were unchanged. The axiom set above matches the other checked proofs in this repository (`Classical.choice`, `Quot.sound`, `propext`).

## What did not work

None recorded for the Lean proof itself. Environment and workflow notes from this first-time external-account run belong in the Issue `/update`, not as proof failures.

## Limits and expert review

This is a known algebraic identity for a prescribed polynomial trajectory at `t = 0`. It does not derive the trajectory from an equation of motion, and it does not prove the parent work–energy theorem. Expert physics review remains pending. No independent human authorship, expert endorsement, or usage figure is asserted.
