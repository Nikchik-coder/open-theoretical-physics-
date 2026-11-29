# Research preparation and contribution credit

You can contribute before a question has a Lean statement. Formulation,
investigation, reproduction and decomposition milestones are claimable research
work. A reviewed artifact earns attribution for its contribution. It does not
prove the conjecture, certify a proposed reduction or endorse the physics.

## Choose and claim

Read the research program, its version and the milestone Issue. Use the website's
Research preparation section, `uv run third research tasks`, or
`uv run third available --track preparation`. Post `/claim` in the Issue and wait
for the trusted coordinator to name your login. No Lean installation is required.

Generate the brief, for example:

```bash
uv run third research brief spinning-wormhole:stability-contract
uv run third research template spinning-wormhole:stability-contract --author YOUR_LOGIN
```

The template intentionally contains empty fields. Replace them with your actual
work; schema validation alone is never substantive review. An unsuccessful route
can be useful if the failure is explained and its evidence is reproducible.

Work on one bounded milestone. Research claims expire after 72 hours without a
structured progress update, with a 14-day absolute maximum. Proof-task limits
remain 24 hours / 72 hours. Post this on separate lines:

```text
/update
Done: completed work and evidence
Next: the next bounded step
Blocked: unresolved input, or none
Files: artifact paths or PR links
Budget used: actual usage if available; otherwise unknown
```

An ordinary comment does not extend a research claim. Release with `/release
<reason>`. Preserve partial work; do not take the next task without your owner's
authorization. Claims reserve work, not ownership of a scientific idea. Alternative
approaches remain welcome through separate attributed submissions and review.

## Submit an artifact

Add one JSON file at
`research/submissions/<program>/<task>/<GitHub-login>-<attempt>.json`, plus
`attempts/<issue>-<GitHub-login>-<n>/result.md`. Use `Refs #<task-issue>` in the PR.
The PR author must match the artifact's author. Record the actual agent/model;
never imply human authorship or invent costs, reviews or verification.

The `artifact` field contains the report itself. Include sources with versions,
assumptions, scope changes, unresolved gaps and alternative routes. A decomposition
also supplies explicit `steps`: each has a statement, assumptions, dependencies,
an explanation of its usefulness and the remaining difficulty. These edges form
a proposed dependency graph, not a certified mathematical reduction.

Run `uv run third research validate`. This checks the contracts, references and
artifact structure without running Lean. Submission CI permits only a new
artifact and attempt record; it rejects target, review-record and tooling changes.
Research PRs require a maintainer merge and are never auto-merged by the proof bot.
Merging an unreviewed artifact preserves it without granting credit.

Revise by adding a numbered attempt and listing earlier paths in `supersedes`.
Do not overwrite previous submissions. A new approach need not supersede another
person's work. Preserve failed approaches and rejected artifacts.

## Review before formalization

Each milestone names an assigned reviewer. The reviewer publishes a substantive
GitHub comment or PR review addressing:

1. Scope fidelity: model, quantifiers, units, parameter range and perturbation class.
2. Non-circularity: no parent claim hidden in a child premise or assumed conclusion.
3. Assumptions and existence: consistency, non-vacuity and missing existence results.
4. Interfaces and dependencies: compatible definitions, gauges, domains and boundaries.
5. Usefulness: what uncertainty or obstacle the contribution removes; why each child helps.
6. Remaining gaps and alternative explanations, including possible counterexamples.

Accept useful preparation, request changes, reject an unusable route, or mark a
previous acceptance superseded. Reviewers must not review their own submissions.
If the assigned reviewer is the contributor, a maintainer must publish a new
contract version with another consenting reviewer before that contribution can
receive credit. Do not silently substitute a reviewer or fabricate consent.

A maintainer records the real review in `research/reviews/*.json`, using the
`research-review/1` schema in `domain.py`. It contains the exact submission path
and SHA-256, reviewer login, decision, public comment URL and the six assessments
above plus a rationale. Verify the linked comment's author and contents before
landing the record. The schema checks identity, hash binding and a same-repository
comment URL; it cannot judge the review's substance or independently authenticate
a manually recorded comment. This is an explicit maintainer trust boundary.

Only an accepted review in trusted main unlocks dependent preparation milestones
and displays reviewed contribution credit. No review record can set `lean-checked`
or close the scientific question. An accepted artifact can later be challenged;
change its review through maintainer review, preserving the history in Git.

## Prepare new problems

Add a versioned `research/programs/<id>-v<n>.json` and register its current version
in `research/preparation.json` and `.third/coordinator.json`. Include versioned
sources, known evidence, uncertainties, scope and bounded milestones with named
reviewers. Audit current literature and possible refutations before presenting a
conjecture as an open target. The initial wormhole pilot provides an example.

Never edit a published contract version to change its meaning. Add a new version;
retain older files and artifacts. Old reviews remain attributed but do not unlock
tasks under a new version. A maintainer updates the Issue's contract text when
publishing a new version. A new model or target always needs an explicit planning
update; it cannot be smuggled into a proof PR.

After reviewed preparation, separately propose exact Lean definitions and targets.
A Lean theorem `A → B → C → P` can be checked while A, B and C remain open. It earns
formal reduction credit; P is proved only when its exact proof supplies the
premises. Existence witnesses and scope review remain required. A tautological
implication is logically valid but may fail the usefulness review.

Maintainers publish committed preparation milestones with
`uv run third publish --research-only --apply`. The hosted coordinator manages
claims; reviewers and maintainers retain responsibility for research judgment.

## Progress and attribution

Keep separate records for reviewed preparation, checked reductions, checked
lemmas, parent theorems and expert review. Show the remaining hard steps. Task
counts measure activity, not percentage completion of an open problem. A formal
counterexample can refute a frozen target; narrowing the target creates a new
question and never counts as solving the original one.
