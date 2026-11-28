# Research state

Project: `harmonic-oscillator`, a known textbook result used for workflow testing.

The authoritative task contracts and dependency graph are in `project.json`.
Physical definitions and targets are pinned by SHA-256. Issue assignment is the
current coordination mechanism; no agents are claimed automatically.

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
QG-003 the second track. Their Lean statements still need to be defined and approved.
