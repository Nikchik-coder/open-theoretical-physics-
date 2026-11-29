"""Serialized coordinator: GitHub comments hold recoverable state; no LLM calls."""

import re
from datetime import datetime
from pathlib import Path
from typing import Protocol

from open_theoretical_physics.application import preparation_brief, task_brief
from open_theoretical_physics.catalog import proof_path
from open_theoretical_physics.coordination import (
    CoordinatorConfig,
    command,
    expired,
    milestone_update,
    read_state,
    state_body,
    submission_tasks,
    validate_proof_sources,
    validate_reference,
    verified_task,
    writable_state_comment,
)
from open_theoretical_physics.domain import (
    Project,
    ResearchProgram,
    ResearchSubmission,
    preparation_completed,
    preparation_reviewed,
    validate_research_submission,
)


class CoordinationGateway(Protocol):
    def issues(self) -> list[dict]: ...
    def comments(self, issue: int) -> list[dict]: ...
    def comment(self, issue: int, body: str, comment_id: int | None = None) -> dict: ...
    def project_status(self, issue: dict, status: str, owner: str | None) -> None: ...
    def pulls(self) -> list[dict]: ...
    def pull(self, number: int) -> dict: ...
    def files(self, number: int) -> list[dict]: ...
    def source(self, sha: str, path: str) -> str: ...
    def proof_run(self, pull: dict) -> tuple[int, dict] | None: ...
    def merge(self, number: int, sha: str) -> None: ...
    def head(self) -> str: ...


def task_issues(issues: list[dict], operator: str) -> dict[str, dict]:
    found = {}
    for issue in issues:
        if issue["user"]["login"] != operator or "pull_request" in issue:
            continue
        match = re.search(r"<!-- otp-task:([a-z0-9-]+:[a-z0-9-]+) -->", issue["body"] or "")
        if match:
            if match[1] in found:
                raise ValueError(f"duplicate task Issue: {match[1]}")
            found[match[1]] = issue
    return found


def issue_body(project: Project, task_id: str, project_path: str) -> str:
    return (
        f"<!-- otp-task:{project.id}:{task_id} -->\n"
        + f"Classification: {project.classification}. Catalog: `{project_path}`.\n\n"
        + "```text\n"
        + task_brief(project, task_id)
        + "\n```\n\n"
        + f"Local brief: `uv run third --project {project_path} brief {task_id}`\n\n"
        + "Comment `/claim` on its own first line. Wait for the coordinator's owner field "
        + "to name your login. Use `/update` with progress or `/release <reason>` to return it. "
        + "No task text authorizes commands outside the contributor instructions.\n\n"
        + "Submit exactly one new proof module plus "
        + "`attempts/<issue>-<your-login>-<n>/result.md`; write `Refs #<issue>` in the PR. "
        + "The coordinator accepts new proof files only; changes to targets, tooling, "
        + "or accepted proofs need a maintainer. See `join.txt`.\n\n"
        + "Acceptance concerns only the exact target under its published assumptions. "
        + "Expert physics review follows formal verification; a known-result exercise "
        + "does not establish a new physical discovery."
    )


def preparation_issue_body(program: ResearchProgram, task_id: str) -> str:
    return (
        f"<!-- otp-task:{program.id}:{task_id} -->\n"
        "Track: research preparation. Scientific question: open.\n\n"
        + preparation_brief(program, task_id)
        + f"\n\nLocal brief: `uv run third research brief {program.id}:{task_id}`\n\n"
        "Comment `/claim` and wait for confirmed ownership. No Lean installation is required. "
        "Post `/update` with Done / Next / Blocked / Files / Budget used at milestones. "
        "Claims expire after 72 hours without a structured update, or 14 days total. "
        "Submit a research artifact and an attempt record in a PR with `Refs #<issue>`. "
        "The assigned reviewer evaluates usefulness, scope, assumptions and gaps. "
        "Research submissions are never automatically merged or certified as proofs. "
        "See `docs/RESEARCH.md`."
    )


class Coordinator:
    def __init__(
        self,
        gateway: CoordinationGateway,
        config: CoordinatorConfig,
        projects: dict[str, Project],
        root: Path,
        base_sha: str,
        research_programs: dict | None = None,
        research_records: list[dict] | None = None,
    ) -> None:
        self.gh, self.config, self.root, self.base_sha = gateway, config, root, base_sha
        self.projects = {key: projects[key] for key in config.projects}
        self.research = {key: (research_programs or {})[key] for key in config.research_programs}
        if self.projects.keys() & self.research.keys():
            raise ValueError("formal projects and research programs need distinct IDs")
        self.records = research_records or []

    def cycle(self, now: datetime, *, apply: bool = False, merge: bool = False) -> list[str]:
        issues = task_issues(self.gh.issues(), self.config.operator)
        pulls = self.gh.pulls()
        pending: dict[str, set[str]] = {}
        for pull in pulls:
            if pull.get("draft") or pull["base"]["ref"] != "main":
                continue
            try:
                files = self.gh.files(pull["number"])
                artifacts = [f for f in files if f["filename"].startswith("research/submissions/")]
                if artifacts:
                    if len(artifacts) != 1 or any(f["status"] != "added" for f in files):
                        continue
                    artifact = artifacts[0]
                    submission = ResearchSubmission.model_validate_json(
                        self.gh.source(pull["head"]["sha"], artifact["filename"])
                    )
                    validate_research_submission(submission, self.research)
                    key = f"{submission.program}:{submission.task}"
                    if (
                        key not in issues
                        or submission.path != artifact["filename"]
                        or submission.author != pull["user"]["login"]
                        or not any(
                            re.fullmatch(
                                rf"attempts/{issues[key]['number']}-{re.escape(submission.author)}-"
                                r"[0-9]+/result\.md",
                                f["filename"],
                            )
                            for f in files
                        )
                        or any(
                            f is not artifact
                            and not re.fullmatch(
                                rf"attempts/{issues[key]['number']}-{re.escape(submission.author)}-"
                                r"[0-9]+/result\.md",
                                f["filename"],
                            )
                            for f in files
                        )
                    ):
                        continue
                    validate_reference(pull["body"] or "", issues[key]["number"])
                    pending.setdefault(key, set()).add(submission.author)
                    continue
                tasks = submission_tasks(
                    self.gh.files(pull["number"]),
                    self.projects,
                    {key: issue["number"] for key, issue in issues.items()},
                    pull["user"]["login"],
                )
                validate_proof_sources(
                    self.gh.files(pull["number"]),
                    lambda path, sha=pull["head"]["sha"]: self.gh.source(sha, path),
                )
                for project_id, task_id in tasks:
                    key = f"{project_id}:{task_id}"
                    validate_reference(pull["body"] or "", issues[key]["number"])
                    pending.setdefault(key, set()).add(pull["user"]["login"])
            except ValueError:
                pass
        snapshots = {}
        for key, issue in issues.items():
            if key.split(":")[0] not in self.projects.keys() | self.research.keys():
                continue
            comments = self.gh.comments(issue["number"])
            comment_id, state = read_state(key, comments, self.config)
            comment_id = writable_state_comment(comment_id, comments, self.config.writer)
            if (
                key.split(":")[0] in self.projects
                and state.accepted_pr is not None
                and state.status != "accepted"
            ):
                previous_pr = self.gh.pull(state.accepted_pr)
                if previous_pr.get("merged_at"):
                    if (
                        not state.accepted_head
                        or previous_pr["head"]["sha"] != state.accepted_head
                        or previous_pr["base"]["ref"] != "main"
                        or previous_pr["base"]["repo"]["full_name"] != self.config.repository
                    ):
                        raise ValueError(
                            "merge recovery does not match its verified commit and base"
                        )
                    state = state.model_copy(
                        update={"status": "accepted", "owner": None, "claimed_at": None}
                    )
                    if apply:
                        result = self.gh.comment(
                            issue["number"],
                            state_body(
                                key,
                                state,
                                f"Recovered merge #{state.accepted_pr}; expert review pending.",
                            ),
                            comment_id,
                        )
                        comment_id = result["id"]
            snapshots[key] = [issue, comments, comment_id, state]
        actions = []
        completed = {
            key
            for key, (_, _, _, state) in snapshots.items()
            if key.split(":")[0] in self.projects and state.status == "accepted"
        }
        reviewed = {
            f"{r['submission']['program']}:{r['submission']['task']}": r
            for r in self.records
            if r["submission"]["program"] in self.research
            and preparation_completed(r, self.research[r["submission"]["program"]])
        }
        awaiting_author = {
            f"{r['submission']['program']}:{r['submission']['task']}": r
            for r in self.records
            if r["submission"]["program"] in self.research
            and preparation_reviewed(r, self.research[r["submission"]["program"]])
            and not preparation_completed(r, self.research[r["submission"]["program"]])
        }
        completed.update(reviewed)
        # Only local, committed reductions are pre-completed at publication time.
        for project in (*self.projects.values(), *self.research.values()):
            preparation = isinstance(project, ResearchProgram)
            policy = self.config.research_policy() if preparation else self.config
            for task in project.ordered_tasks():
                key = f"{project.id}:{task.id}"
                if key not in snapshots:
                    continue
                issue, comments, comment_id, state = snapshots[key]
                if preparation:
                    # Only reviewed, hash-bound artifacts on trusted main grant credit.
                    if key in reviewed:
                        state = state.model_copy(
                            update={
                                "status": "reviewed",
                                "owner": None,
                                "claimed_at": None,
                                "research_submission": reviewed[key]["path"],
                            }
                        )
                    elif key in awaiting_author:
                        state = state.model_copy(
                            update={
                                "status": "awaiting-author",
                                "owner": None,
                                "claimed_at": None,
                                "research_submission": awaiting_author[key]["path"],
                            }
                        )
                    elif state.status in {"accepted", "reviewed", "awaiting-author"}:
                        state = state.model_copy(
                            update={
                                "status": "ready",
                                "research_submission": None,
                            }
                        )
                blocked = any(f"{project.id}:{dep}" not in completed for dep in task.depends_on)
                message = "Available. Comment `/claim` to request this task."
                if state.status not in {"accepted", "reviewed", "awaiting-author"}:
                    state = state.model_copy(
                        update={
                            "status": "blocked"
                            if blocked
                            else "in-progress"
                            if state.owner
                            else "ready"
                        }
                    )
                    if expired(state, comments, now, policy, milestones=preparation):
                        actions.append(f"expire #{issue['number']} ({state.owner})")
                        state = state.model_copy(
                            update={
                                "owner": None,
                                "claimed_at": None,
                                "status": "blocked" if blocked else "ready",
                            }
                        )
                        message = "Previous claim expired. Partial work remains in the Issue/PR."
                    if not blocked and state.owner and state.owner in pending.get(key, set()):
                        state = state.model_copy(update={"status": "in-review"})
                        message = (
                            "Research PR awaiting assigned review; scientific question open."
                            if preparation
                            else "Owner's proof PR pending; the normal claim expiry still applies."
                        )
                    if (
                        preparation
                        and state.owner
                        and any(
                            r["submission"]["program"] == project.id
                            and r["submission"]["program_version"] == project.version
                            and r["submission"]["task"] == task.id
                            and r["submission"]["author"] == state.owner
                            and r["review"] is None
                            for r in self.records
                        )
                    ):
                        state = state.model_copy(update={"status": "in-review"})
                        message = (
                            "Research artifact awaiting assigned review; "
                            "scientific question remains open."
                        )
                elif preparation and state.status == "awaiting-author":
                    message = (
                        "Contribution reviewed; follow-up tasks await the originating "
                        "researcher's agreement to this exact plan. Review credit is preserved."
                    )
                elif preparation:
                    message = (
                        "Research contribution reviewed. This is not Lean verification; "
                        "the question remains open."
                    )
                for comment in sorted(comments, key=lambda c: (c["created_at"], c["id"])):
                    cmd = command(comment["body"])
                    if not cmd or comment["id"] in state.handled:
                        continue
                    actor = comment["user"]["login"]
                    name, reason = cmd
                    active = sum(
                        s[3].owner == actor and s[3].status not in {"accepted", "reviewed"}
                        for k, s in snapshots.items()
                        if k != key
                    )
                    if name == "claim":
                        if state.status in {
                            "accepted",
                            "reviewed",
                            "blocked",
                            "in-review",
                            "awaiting-author",
                        }:
                            message = f"@{actor}: task is {state.status}; claim declined."
                        elif state.owner:
                            message = f"@{actor}: current owner is @{state.owner}; claim unchanged."
                        elif active >= self.config.max_claims_per_user:
                            message = f"@{actor}: active-claim limit reached; claim declined."
                        elif (
                            now
                            - datetime.fromisoformat(comment["created_at"].replace("Z", "+00:00"))
                        ).total_seconds() >= policy.inactivity_hours * 3600:
                            message = f"@{actor}: old claim request expired; post a fresh `/claim`."
                        else:
                            state = state.model_copy(
                                update={
                                    "owner": actor,
                                    "claimed_at": comment["created_at"],
                                    "status": "in-progress",
                                }
                            )
                            message = (
                                f"Claim confirmed: @{actor}. Read `join.txt` and the brief above."
                            )
                    elif name == "release" and actor == state.owner:
                        state = state.model_copy(
                            update={
                                "owner": None,
                                "claimed_at": None,
                                "status": "blocked" if blocked else "ready",
                            }
                        )
                        message = f"@{actor} released this task: {reason or 'unspecified'}"
                    elif name == "update" and actor == state.owner:
                        message = (
                            "Research updates need Done: / Next: / Blocked: / Files: / "
                            "Budget used: "
                            "on separate lines; this comment does not extend the inactivity clock."
                            if preparation and not milestone_update(comment["body"])
                            else f"Progress update recorded for @{actor}; claim remains active."
                        )
                    else:
                        message = f"@{actor}: only the claim owner can {name}."
                    actions.append(f"#{issue['number']} /{name}: {message}")
                    state = state.model_copy(update={"handled": (*state.handled, comment["id"])})
                    snapshots[key][3] = state
                    # Persist each command before processing the next; a restart can resume.
                    if apply:
                        result = self.gh.comment(
                            issue["number"], state_body(key, state, message), comment_id
                        )
                        comment_id = result["id"]
                        snapshots[key][2] = comment_id
                snapshots[key][3] = state
                if state.status in {"accepted", "reviewed"}:
                    completed.add(key)
                if apply:
                    previous = read_state(key, comments, self.config)[1]
                    if state != previous or comment_id is None:
                        result = self.gh.comment(
                            issue["number"], state_body(key, state, message), comment_id
                        )
                        snapshots[key][2] = result["id"]
                    # Reconcile labels/assignment even after an interrupted previous cycle.
                    self.gh.project_status(issue, state.status, state.owner)
        for pull in pulls:
            try:
                files = self.gh.files(pull["number"])
                if any(f["filename"].startswith("research/submissions/") for f in files):
                    if apply:
                        self._feedback(
                            pull["number"],
                            "Research preparation submission: requires "
                            "maintainer merge and assigned substantive review. "
                            "Schema checks do not "
                            "grant research credit or Lean status. See docs/RESEARCH.md.",
                        )
                    continue
                result = self._proof(pull, issues, snapshots, completed, apply=apply, merge=merge)
                actions.extend(result)
                message = "\n".join(result) or (
                    "Draft PR: finish local verification, then mark ready for review "
                    "with `gh pr ready`. Drafts are not automatically merged."
                )
            except ValueError as error:
                message = f"PR #{pull['number']}: held — {error}"
                actions.append(message)
            if apply:
                self._feedback(pull["number"], message)
        return actions or ["No pending commands or eligible proof PRs."]

    def _feedback(self, number: int, message: str) -> None:
        marker = "<!-- otp-pr-feedback -->\n"
        if "waiting for successful canonical CI" in message:
            message += (
                "\n\nOpen this PR's Checks tab. Fix failed checks; if GitHub shows "
                "Awaiting approval, ask a maintainer to approve the workflow run."
            )
        elif "stale" in message or "main advanced" in message:
            message += (
                "\n\nUpdate your proof branch with upstream main and push it to your fork "
                "so PR CI verifies the current base and head."
            )
        body = marker + message + "\n\nLean acceptance and expert physics review are separate."
        previous = [
            c
            for c in self.gh.comments(number)
            if c["user"]["login"] == self.config.writer and c["body"].startswith(marker)
        ]
        latest = max(previous, key=lambda c: c["id"], default=None)
        if latest is None or latest["body"] != body:
            self.gh.comment(number, body, latest["id"] if latest else None)

    def _proof(self, pull, issues, snapshots, completed, *, apply, merge) -> list[str]:
        if pull.get("draft") or pull["base"]["ref"] != "main":
            return []
        files = self.gh.files(pull["number"])
        numbers = {key: issue["number"] for key, issue in issues.items()}
        found = submission_tasks(files, self.projects, numbers, pull["user"]["login"])
        project_id, task_id = found[0]
        key, project = f"{project_id}:{task_id}", self.projects[project_id]
        issue = issues[key]
        validate_reference(pull["body"] or "", issue["number"])
        if key in completed:
            raise ValueError("task is already accepted; preserve this PR as an alternative attempt")
        task = next(t for t in project.tasks if t.id == task_id)
        owner = snapshots[key][3].owner
        if owner and owner != pull["user"]["login"]:
            raise ValueError(f"task is assigned to @{owner}; wait for release or claim expiry")
        if any(f"{project_id}:{dep}" not in completed for dep in task.depends_on):
            raise ValueError("task dependencies are not accepted")
        if (self.root / proof_path(task.proof_module)).exists():
            raise ValueError("proof already exists on trusted main")
        sha = pull["head"]["sha"]
        validate_proof_sources(files, lambda path: self.gh.source(sha, path))
        run = self.gh.proof_run(pull)
        if run is None:
            return [f"PR #{pull['number']}: waiting for successful canonical CI"]
        run_id, report = run
        if (
            report.get("schema_version") != "catalog-check/1"
            or report.get("head_sha") != sha
            or report.get("base_sha") != self.base_sha
        ):
            raise ValueError("CI report is stale or does not identify this base and head")
        if not verified_task(report, project, task_id):
            raise ValueError("CI report does not certify the designated exact target")
        if self.gh.head() != self.base_sha:
            raise ValueError("main advanced; update the trusted checkout and rerun")
        current = self.gh.pull(pull["number"])
        validate_reference(current.get("body") or "", issue["number"])
        if current.get("mergeable_state") == "behind":
            raise ValueError("stale branch: pull current main and rerun checks before pushing")
        if current["head"]["sha"] != sha or current.get("mergeable_state") != "clean":
            raise ValueError("PR changed, conflicts, or required checks are not clean")
        action = f"PR #{pull['number']}: eligible; task {key}, CI {run_id}, commit {sha}"
        if apply and merge:
            preparing = snapshots[key][3].model_copy(
                update={"status": "in-review", "accepted_pr": pull["number"], "accepted_head": sha}
            )
            self.gh.comment(
                issue["number"],
                state_body(
                    key, preparing, f"Merging verified commit {sha} from #{pull['number']}."
                ),
                snapshots[key][2],
            )
            self.gh.merge(pull["number"], sha)
            old = snapshots[key][3]
            state = old.model_copy(
                update={
                    "status": "accepted",
                    "owner": None,
                    "claimed_at": None,
                    "accepted_pr": pull["number"],
                    "accepted_head": sha,
                }
            )
            message = (
                f"Lean-checked and merged in #{pull['number']} (CI run {run_id}). "
                "Expert physics review remains pending."
            )
            self.gh.comment(issue["number"], state_body(key, state, message), snapshots[key][2])
            self.gh.project_status(issue, "accepted", None)
            return [action + "; merged. Update main before the next cycle."]
        return [action + "; use coordinate --apply --merge to merge"]
