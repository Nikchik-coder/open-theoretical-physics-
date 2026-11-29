# Nonnegative cut weights — laptop workflow exercise

Refs #9. Contributor: Nikchik-coder. Agent: Codex; exact model identifier and
metered usage were not recorded. This is one maintainer-assisted control
contribution, not a claim of independent community participation.

The existing weight nonnegativity hypothesis is preserved. The proof applies
finite-sum nonnegativity twice to the approved definition of cut weight. It proves
`OpenTheoreticalPhysics.EntropyGraph.CutNonnegative` for every finite network
and every side, including empty sides and zero weights.

Local `third check --catalog --allow-open` passed the exact target and axiom audit.
The other graph targets remain open; the original oscillator remains Lean-checked.
CI and the laptop coordinator are the subsequent checks, not results assumed here.
The claim and confirmed assignment are recorded in Issue #9. A second coordinator
invocation preserved the assignment without processing the claim twice.

No model, target, dependency pin, reduction or checker is changed by this PR.
This known finite-graph lemma does not certify holographic entropy vectors or
establish a new physics result. Expert physics review remains pending.

Actual graph-project report:

```json
{
  "schema_version": "lean-check/1",
  "project": "entropy-graphs",
  "toolchain": "leanprover/lean4:v4.24.0",
  "tasks": [
    {
      "task": "cut-nonnegative",
      "target": "OpenTheoreticalPhysics.EntropyGraph.CutNonnegative",
      "declaration": "OpenTheoreticalPhysics.EntropyGraph.cut_nonnegative",
      "axioms": [
        "Classical.choice",
        "Quot.sound",
        "propext"
      ],
      "status": "lean-checked"
    },
    {
      "task": "symmetry-reduction",
      "target": "OpenTheoreticalPhysics.EntropyGraph.SymmetryReduction",
      "declaration": "OpenTheoreticalPhysics.EntropyGraph.symmetry_of_steps",
      "axioms": [
        "Classical.choice",
        "Quot.sound",
        "propext"
      ],
      "status": "lean-checked"
    }
  ],
  "open_tasks": [
    "cut-complement",
    "minimum-exists",
    "boundary-symmetry",
    "two-edge-certificate"
  ],
  "goal": "open",
  "expert_review": "pending",
  "scope": "Exact targets under listed assumptions; no empirical verdict."
}
```
