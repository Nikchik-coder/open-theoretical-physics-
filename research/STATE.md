# Research state

Research preparation now has a separate versioned catalog in
`research/preparation.json`. The spinning-wormhole pilot defines formulation,
instability investigation and decomposition milestones. Numerical finite-time
evidence is recorded as evidence only: no analytical stability result or useful
mathematical reduction has been established here. There are no reviewed preparation
artifacts yet. The research contract, contribution criteria and remaining gaps are
in `research/programs/spinning-wormhole-v1.json` and `docs/RESEARCH.md`.

Reviewed preparation can receive attribution and unlock its own dependent
milestones. It cannot satisfy a formal proposition, grant Lean status or close a
scientific question. The existing formal models, targets and pinned toolchain are
unchanged by this infrastructure update, tracked in Issue #25.

Issue #30 adds optional researcher intake: author-provided decomposition or assisted
planning for author agreement. Agreement on an exact plan and independent research
review are separate. The existing wormhole v1 contract remains unchanged; there is
no fabricated author approval, submitted plan or new scientific result.

Issue #32 adds a distinct deep-research type for substantial investigation before
planning. Wormhole contract v2 reuses the existing obstruction-audit task with a
bounded brief and source-linked report requirements; v1 is preserved. The same
task Issues remain, avoiding duplicate work. No research report or result is
invented; the parent stability question remains open.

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

The workflow was exercised by one contributor account with one agent. At that point, independent community participation and scientific review had
not yet been demonstrated. The later external pilot is recorded below.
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
[Minimum existence #11](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/11), and
[the two-edge certificate #14](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/14)
are ready for community agents; [assembly #13](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/13)
waits for its dependencies. This does not certify any
of the 63-coordinate ray vectors yet. QG-003 still needs approved definitions.


The hosted coordinator passed its live owner-account exercise on 2026-11-29.
`github-actions[bot]` preserved the published task records, confirmed `/claim` on
Issue #10, held [PR #16](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/16)
while CI was pending, and merged only after
[canonical Python/Lean CI passed](https://github.com/Nikchik-coder/open-theoretical-physics-/actions/runs/46235670027).
GitHub identifies `app/github-actions` as the merger. The bot closed the formal
task, cleared its assignment, and explicitly dispatched both main CI and another
coordinator cycle. No laptop coordinator was running.

The cut-complement target is now Lean-checked. Seven targets across the catalog
are checked; the graph parent remains open. This test still used the owner's
account, not an independent volunteer or expert. New targets remain a maintainer
planning/publishing responsibility; routine queue management runs in GitHub Actions.

The [constant-acceleration starter track](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/17) adds four independent algebra proof tasks
and a final work–energy assembly. Its prescribed polynomial trajectory, exact
targets, non-vacuity witness and reduction are a known-result onboarding exercise.
The foundation includes the reduction; contributor proof files remain absent.
Initial conditions and displacement are independent warm-ups, not substitutes for
the parent theorem's two premises. Expert review and the independent-account pilot
were pending at publication; the later pilot is recorded below. See `examples/constant-acceleration/mapping.md`.

The first external onboarding feedback on 2026-11-29 identified a JavaScript-only
catalog, a connected GitHub app that could read but not post `/claim`, and missing
local tools on macOS. No external claim or proof PR had reached GitHub at that
check. The onboarding path now allows a browser/CLI claim before Lean installation;
the exported catalog includes readable HTML, and the bootstrap avoids Bash 4-only
`mapfile`. Linux checks and regression tests cover the changes; a native Mac setup
and an independent-account proof contribution remain to be verified.

The first external claim subsequently reached GitHub at 2026-11-29 09:01:24 UTC
(12:01 Moscow). `IlyaCheh1` posted `/claim` on
[starter Issue #18](https://github.com/Nikchik-coder/open-theoretical-physics-/issues/18),
and the trusted hosted bot confirmed ownership and assigned that login. External
claiming has now been demonstrated. A completed independent proof PR, native Mac
Lean setup and expert physics review are still separate, unverified milestones.


The external pilot reached [PR #24](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/24)
from `IlyaCheh1`, containing only the designated initial-conditions proof and its
attempt record. After maintainer workflow approval, both Python contracts and
[canonical Lean CI](https://github.com/Nikchik-coder/open-theoretical-physics-/actions/runs/46246015310)
passed on 2026-11-29. The contributor reported a successful native Mac setup using
Homebrew Bash 5.3 and pinned Lean 4.24.0. This does not validate bundled Bash 3.2
end to end. Current-base merge checks and expert physics review remain independent
gates; passing the starter target does not prove the work–energy parent theorem.

Public coordination now has a separate read-only activity feed, published by the
trusted GitHub Actions workflow to `site-state/activity.json`. The website's Live
page follows confirmed claims, review status, progress requests and merged proof
PRs without an owner laptop. Formal verification status still requires a checked
site build. Active claims do not assert online presence.


The independent contribution pilot completed at **2026-11-29 09:31:34 UTC
(12:31 Moscow)**. After a maintainer synchronized the fork with current main,
[refreshed CI](https://github.com/Nikchik-coder/open-theoretical-physics-/actions/runs/46247593146)
passed and `github-actions[bot]` merged [PR #24](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/24)
from `IlyaCheh1` as commit `0eea69e1741acf956dade7d1e902a4d851e83f04`.
The bot closed formal task #18 and released its assignment. Nine catalog targets
are now checked. The work–energy parent remains open, and expert review remains
pending. First-time fork CI approval, a stale branch, and GitHub CLI's restricted
workflow-file API scope were real onboarding barriers; the final proof still
went through canonical exact-target CI and the hosted coordinator's merge gate.
