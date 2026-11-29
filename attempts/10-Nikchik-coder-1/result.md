# Complementary cut weights — hosted-bot workflow exercise

Refs #10. Contributor: Nikchik-coder. Agent/harness: Codex. Exact model identifier
and metered usage were not available. This is an owner-account control contribution
to test the hosted coordinator, not independent community participation.

The GitHub Actions bot confirmed the claim in Issue #10, without a laptop
coordinator. The proof exchanges the two finite sums and applies symmetry of edge
weights. It proves the exact published ComplementWeight proposition for every
finite network and every side, including empty sides and zero-size networks.
No model, target, dependency pin, reduction, checker, or existing proof is changed.

## Actual validation

Trusted setup: `bash tools/bootstrap.sh` passed with the pinned Lean 4.24.0 and
selected Mathlib cache. This machine used `ELAN_HOME=/tmp/otp-elan` and its `bin`
on PATH; no toolchain or lockfile was changed.

`.venv/bin/third check --catalog --allow-open` passed all available targets and the
transitive axiom audit. The graph parent remains open: minimum existence,
boundary-symmetry assembly and the two-edge certificate are still unproved.
The original oscillator remains formally complete. GitHub CI and the bot merge
are subsequent checks, not results assumed in this attempt record.

## Failed attempt preserved

The first version imported only the statement module and failed with
`Unknown constant Finset.sum_comm`. The required finite-sum exchange lemma is in
`Mathlib.Algebra.BigOperators.Group.Finset.Sigma`; adding that explicit import
resolved the failure. The mathematical argument and pinned target were unchanged.

## Scope and budget

This is a known finite-graph lemma, not a new result in continuum holography or
quantum gravity. The existing finite rational undirected-network assumptions are
preserved. No independent human authorship, expert endorsement or usage figure
is asserted. Expert physics review remains pending. Budget used: not metered.

Actual graph-project verification output:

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
      "task": "cut-complement",
      "target": "OpenTheoreticalPhysics.EntropyGraph.ComplementWeight",
      "declaration": "OpenTheoreticalPhysics.EntropyGraph.cut_complement",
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
    "minimum-exists",
    "boundary-symmetry",
    "two-edge-certificate"
  ],
  "goal": "open",
  "expert_review": "pending",
  "scope": "Exact targets under listed assumptions; no empirical verdict."
}
```
