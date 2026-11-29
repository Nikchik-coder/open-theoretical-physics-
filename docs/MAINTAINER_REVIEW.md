# Maintainer-side research review sessions

The GitHub Actions bot handles mechanical checks and coordination. A separate
maintainer-side agent session can examine research, decomposition and deep-research
submissions and **draft a review for approval**. This is the selected test-phase
authority. The agent's recommendation does not establish scientific truth or
independent human expertise.

## Start a session

Use a trusted checkout of upstream main and your own preferred agent account.
Keep contributor branches out of this checkout. Run:

```bash
git pull --ff-only upstream main
uv run third research review-queue --github --limit 10
```

The queue lists unreviewed merged artifacts and candidate open submission PRs.
PR candidates still need structural validation. It explicitly reports unscanned
PRs and unlisted local artifacts. An empty, fully scanned queue means stop; do not
invent a review. Commands read GitHub through the existing `gh` login and never
post, merge, alter claims, launch a model or start background polling. This can
coexist with the hosted coordinator; it is not a second coordination writer.

Give your agent this prompt from the trusted checkout:

> Read AGENTS.md and .third/roles/research-reviewer.md. Review at most one pending
> research submission using the draft-only maintainer workflow. Limit this session
> to 25 tool calls and 20 minutes, with an approval summary under 1,200 words.
> When you hit the budget, stop and report what you have; mark the rest as not
> checked. Produce a local agent-attributed review draft and present it for my
> approval. If nothing is pending, report that and stop.

This runs within an agent session you start; it does not install another model
service or use a repository API key. Another maintainer may run the same workflow
with their agent. The program's assigned reviewer must still be independent of
the submission author and must agree before their identity is used publicly.

## Review one exact artifact

For an open PR, replace `PR_NUMBER` with its number:

```bash
uv run third research review-brief --pull PR_NUMBER
uv run third research review-brief --pull PR_NUMBER --template
```

For a merged artifact, pass its repository-relative JSON path instead of `--pull`.
Packets contain the trusted current program, submitted artifact, byte hashes,
assigned reviewer through the task contract, and the PR head and attempt record
when applicable. PR reads use an immutable revision and recheck the head after
reading. They never check out or execute the contributor's code. Protected-path
changes, author mismatch, obsolete contracts and self-review are rejected.

Save and fill the incomplete template under `.third/local/research-reviews/`.
Those owner-local drafts are gitignored. Use English. Keep actual agent/model
attribution, concrete six-part assessments and a source-check log. `checked`
means the agent actually inspected that source; mark inaccessible and unexamined
sources accordingly. Validation cannot authenticate these assertions or judge
the report's scientific quality. Useful negative results and incomplete but
substantive decompositions may deserve preparation credit.

Before presenting an approval draft:

```bash
uv run third research review-check .third/local/research-reviews/draft.json
uv run third research review-check .third/local/research-reviews/draft.json --markdown
```

These checks reread the exact artifact, current contract, assigned reviewer and
PR head. A stale draft needs substantive re-review. The `maintainer-review-draft/1`
format is distinct from a trusted `research-review/1` record and cannot be used
as one. A matching hash is not a substantive endorsement.

## Human approval and publication

The maintainer examines the draft's reasoning, decisive sources and unchecked
claims. If the named reviewer is another person, get their adoption or request a
consenting reviewer through a versioned contract update. Do not impersonate them.
After explicit approval to publish, the assigned reviewer posts the adopted
review in English with agent assistance disclosed. A maintainer then records that
real public review using the existing [hash-bound review workflow](RESEARCH.md#review-before-formalization).
Recheck the source and draft before publication; never transfer approval to a
changed submission by replacing hashes.

There is no automatic publish or accept command in this workflow. Merging an
artifact, accepting its usefulness, granting contribution credit, obtaining
originating-author agreement and proving a formal target are separate steps.
Assisted decomposition still needs the author's exact-version agreement before
unlocking follow-up work. Hard or disputed physics claims require appropriate
human expertise; Lean remains the acceptance gate for formal scientific results.
