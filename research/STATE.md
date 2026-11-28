# Research state

Project: `harmonic-oscillator`, a known textbook result used for workflow testing.

The authoritative task contracts and dependency graph are in `project.json`.
Physical definitions and targets are pinned by SHA-256. Issue assignment is the
current coordination mechanism; no agents are claimed automatically.

The foundation contains the model, target propositions, an equilibrium witness,
and the checked-reduction implementation. The subproofs and final assembly are
the first contributor workflow exercise. Run `uv run third check --allow-open`
for current formal status; do not infer it from this summary.

Expert review is **pending**. No expert endorsement or independent scientific
review has been supplied. The idealized model excludes damping and driving and
assumes a differentiable trajectory for every real time.

No failed research approaches are recorded yet. Future failures belong in
`attempts/`, linked from their task Issues.
