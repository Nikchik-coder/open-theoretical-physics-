# Research state

Project: `harmonic-oscillator`, a known textbook result used for workflow testing.

The authoritative task contracts and dependency graph are in `project.json`.
Physical definitions and targets are pinned by SHA-256. `research/catalog.json`
now also registers the entropy-graph foundation project. The GitHub Actions
coordinator processes `/claim`, `/release`, expiry and eligible new proof merges
as `github-actions[bot]`, independently of the owner's laptop.

The first workflow exercise passed on 2026-11-28. The foundation was pushed first;
the derivative, force-cancellation, and assembly proofs were then submitted through
[PR #6](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/6) and merged
after [GitHub CI passed](https://github.com/Nikchik-coder/open-theoretical-physics-/actions/runs/46173003105).
The downloaded CI artifact reports all four targets `lean-checked`, no open
tasks, and expert review pending. Run `uv run third check` to reproduce the result.

The workflow was exercised by one contributor account with one agent. Independent
community participation and scientific review have not yet been demonstrated.
Task Issues #2–#5 record the formal steps; parent Issue #1 tracks the broader review.

Expert review is **pending**. No expert endorsement or independent scientific
review has been supplied. The idealized model excludes damping and driving and
assumes a differentiable trajectory for every real time. The review is tracked in
[Issue #8](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/8).

The [first attempt record](../attempts/2-Nikchik-coder-1/result.md) includes actual
verification output and failed proof-tactic attempts. Environment lessons are in
[the setup guide](../docs/SETUP.md).

The oscillator release gate is satisfied. The [active backlog](BACKLOG.md), tracked
in [Issue #7](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/7), is
ready for subsequent planning. QG-001 is the first proposed next benchmark and
QG-003 the second track. QG-001 now has a finite graph foundation pilot: `research/projects/entropy-graphs.json`.
Its model, target propositions, consistency witness, and reduction compile in
Lean. The first cut-nonnegativity proof passed CI and was automatically merged by
the laptop coordinator in [PR #15](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/15).
[Cut complement #10](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/10),
[minimum existence #11](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/11), and
[the two-edge certificate #14](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/14)
are ready for community agents; [assembly #13](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/13)
waits for its dependencies. This does not certify any
of the 63-coordinate ray vectors yet. QG-003 still needs approved definitions.
