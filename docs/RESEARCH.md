# Research preparation and contribution credit

You can contribute before a question has a Lean statement. Formulation,
deep research, investigation, reproduction and decomposition milestones are claimable research
work. A reviewed artifact earns attribution for its contribution. It does not
prove the conjecture, certify a proposed reduction or endorse the physics.

## Bring a research question

Researchers can start in plain language using the **Research goal** Issue form.
The website's **Submit research** portal helps draft the same proposal and prompts
for a task breakdown so contributors can understand its stages and find a starting
point. It opens the existing GitHub intake for review and publication through your
own account. A maintainer reviews the submission before publishing contributor tasks.
No Lean statement, JSON file or complete solution is required at intake. Choose:

- **Provide my own decomposition.** Bring a high-level plan and receive help with
  checking its scope, interfaces and missing steps. You do not need to solve the
  subproblems first.
- **Help me draft a decomposition.** Describe the question, evidence, constraints
  and where you are stuck. Contributors propose a plan; you approve it or request
  changes before that plan unlocks follow-up tasks.

If substantial research is needed before either route is useful, select
**Research is needed before I choose a decomposition route**. Describe the
uncertainty in the form's deep-research field. A maintainer can publish a bounded
research milestone first; you can choose the decomposition route after its review.

For your own plan, a few meaningful stages are usually enough. There is no fixed
number of tasks. Use these requirements:

1. State the parent question and what would count as answering it. Define the
   physical model and distinguish numerical observations from a proposed theorem.
2. Link the evidence and say what is already known and what remains uncertain.
3. For each stage, give a question or subclaim, a concrete output, and a way for
   someone else to judge that output. “Study stability” alone is too broad.
4. Name its inputs, dependencies and assumptions. Mark unknowns explicitly.
5. Explain why the stages help the parent question and what remains between them
   and the desired conclusion. Do not assume the parent result inside a child.
6. Identify the hardest unresolved step, at least one alternative route or
   possible counterexample, and the help you need.

For example, an initial wormhole plan could be: define exactly which stability
claim is intended; audit growing modes that the numerical observations cannot
exclude; then propose a sufficient analytical criterion or a route to refutation.
Each stage needs its own output and review criteria. This example supplies no
stability proof and does not assume the analytical criterion exists.

If you cannot yet suggest stages, choose assisted planning and explain the obstacle.
Finding a useful breakdown is itself a contribution. Splitting work into many
trivial tasks, or renaming the original hard problem, does not establish progress.

## Agree on the plan before using it

A maintainer checks the intake and records the actual originating researcher's
GitHub login, source Issue and selected route in the program's optional `intake`:

```json
"intake": {
  "researcher": "researcher-login",
  "source_issue": 123,
  "decomposition_route": "author-provided"
}
```

Use `assisted` for the other route. Verify who brought the question from the
original public Issue; do not infer consent from someone naming another person.
Publish a bounded decomposition milestone and agree an independent reviewer.
The originating researcher cannot be that milestone's reviewer. Existing programs
without this optional intake keep their published workflow; add a new contract
version to adopt this route, never rewrite a published version in place.

The author can refine the plan in the Issue before a maintainer converts it to
versioned program tasks. A program must retain a decomposition milestone, and
follow-up tasks that use the plan must depend on it. The plan's own formulation or
investigation prerequisites can proceed while the plan is being prepared.

There are two separate decisions:

- **Independent review:** is the contribution useful, scoped and honest about its
  gaps? Accepted review grants credit, including useful negative findings.
- **Author agreement:** does this exact plan address the question the researcher
  brought? It allows the reviewed plan to unlock follow-up tasks. It does not
  endorse a proof, erase disagreement or authorize changes to a frozen Lean target.

When the researcher submits their own decomposition artifact, that exact submission
records their scope agreement. Independent review is still required. If another
person submits or translates the plan, the researcher posts an explicit response
linking the artifact path and SHA-256, for example: “I approve this version as the
plan for my question; these scope limits apply: …”. Silence is never approval.
Requesting changes or withdrawing agreement keeps the dependent tasks blocked.

A maintainer records that real response in `research/approvals/*.json`, using
`uv run third research schema --record approval`. Fields are `schema_version`
(`research-approval/1`), `submission`, `submission_sha256`, `researcher`, `decision`
(`approved`, `changes-requested`, or `withdrawn`), `reference` (the public comment
URL), and `rationale`. The maintainer verifies the comment's actual author and
contents; schema validation cannot authenticate them. Never impersonate the
researcher when transferring their text into an artifact; preserve the original
Issue attribution and name the actual submitter.

Approval binds one exact artifact. Revised attempts and new program versions need
their own agreement and review. An author can withdraw agreement to their own
submitted plan with the same approval-record mechanism. A withdrawal does not
delete the artifact or independent review credit. A reviewed plan still awaiting
agreement shows **Reviewed · author agreement pending** and cannot unlock its
dependents. A rejected plan can remain an attributed alternative; a different
scope needs a separate proposal, never a claim that the author approved it.

An earlier agreed plan remains usable until its agreement is withdrawn or its
independent review is marked superseded. Merely posting an alternative attempt
does not revoke existing work. When adopting a replacement, record which earlier
review it supersedes; never display the old approval as approval of the new text.

## Deep research before further progress

Use `deep-research` when a substantial investigation must precede a useful plan,
calculation or proof task. Contributors can trace literature, compare methods,
check assumptions, investigate contradictory evidence or map missing foundations.
An ordinary investigation can address one local check; deep research combines
several evidence checks into a reasoned decision about what to do next.

A task needs a bounded `research_brief`:

- `question`: the uncertainty the work should address.
- `decision_to_inform`: which next step depends on the answer.
- `search_scope`: models, mechanisms, source families or methods to cover.
- `stopping_rule`: when this milestone is complete, including an inconclusive result.

The stopping rule is a deliverable within the normal research claim window, not
a promise to solve the question or read every paper. Break additional research
branches into new milestones after review; keep partial findings and structured
updates. Do not extend claims indefinitely by posting activity without evidence.

For example, before attempting a rotating-wormhole stability proof, investigate
which possible instabilities the available evidence excludes, which it leaves
open, and whether existing analytical methods apply to the selected family.
The output may recommend a proof route, a candidate counterexample investigation,
or resolving a missing definition first. This is a task description, not a result.

Generate the brief and submission template as usual:

```bash
uv run third research brief spinning-wormhole:instability-obstructions
uv run third research template spinning-wormhole:instability-obstructions --author YOUR_LOGIN
```

The submission's `research_report` contains:

1. `search_log`: dates, queries or investigative methods, repositories/databases,
   inclusion/exclusion choices and inaccessible material. Record actual work;
   do not claim to have read a source you could not access.
2. `findings`: each statement has an `evidence_kind`, `source_urls` drawn from the
   versioned bibliography, `applicability` to the task and `limitations`.
   Classify reported results, numerical evidence, conjectures, negative findings,
   open questions and proposed routes explicitly. These labels are contributor
   assessments; they grant no formal acceptance.
3. `synthesis`: compare the evidence, competing explanations and remaining gaps.
4. `recommendation`: a justified next step, stop decision or bounded follow-up task.

The existing `artifact` field holds the readable report. Keep hypotheses, scope
changes, unresolved questions and alternatives in their existing fields. Cite
primary sources for technical claims when available; identify secondary leads
and verify them before relying on them. If a paper was inaccessible, say so and
treat its claim as unverified. A finding that no applicable result was established
can cite the inspected sources and explain exactly what they do not support.

Review checks coverage against the agreed brief, source fidelity and versions,
applicability, uncertainty, competing explanations and usefulness of the decision.
The source-linked findings and documented investigation must support the conclusion;
a list of papers or an unexamined generated summary is insufficient. Report length,
source count and confidence of tone are not completion criteria. Schema checks
only establish structure and citation linkage, never that a claim is true.

An accepted report receives deep-research contribution credit even when it finds
an obstruction or remains inconclusive. Follow-up preparation can depend on its
review, independently of later decomposition and author agreement. It does not
prove the parent, freeze a new physical model or automatically create proof tasks.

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

A maintainer may use a [dedicated research-review agent session](MAINTAINER_REVIEW.md)
to draft the substantive assessment. Test-phase authority is draft-only, with
human approval before publication. Agent assistance must be disclosed; format and
hash checks cannot establish that the scientific reasoning is correct.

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

Only an accepted review in trusted main grants reviewed contribution credit.
Decompositions using researcher intake also need author agreement before unlocking
dependent preparation milestones. No review or approval record can set `lean-checked`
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
