"""CLI composition for Actions, local previews, publishing, and contributor commands."""

import fcntl
import json
import os
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path

from open_theoretical_physics.adapters.actions import require_actions_context
from open_theoretical_physics.adapters.github import GitHub
from open_theoretical_physics.adapters.lean import LeanVerifier
from open_theoretical_physics.adapters.research_repository import load_research, research_records
from open_theoretical_physics.catalog import load_catalog
from open_theoretical_physics.coordination import (
    CoordinatorConfig,
    TaskState,
    read_state,
    state_body,
    utc_now,
)
from open_theoretical_physics.coordinator import (
    Coordinator,
    issue_body,
    preparation_issue_body,
    task_issues,
)
from open_theoretical_physics.domain import preparation_completed, preparation_reviewed


@contextmanager
def laptop_lock(root: Path):
    path = root / ".third/local/coordinator.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError("another coordinator is running on this laptop") from error
        yield


def trusted_head(root: Path, github: GitHub) -> str:
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    dirty = subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=no"],
        cwd=root,
        text=True,
    ).strip()
    if dirty or sha != github.head():
        raise ValueError("coordinator requires a clean checkout of current main; update it first")
    return sha


def load_config(root: Path) -> CoordinatorConfig:
    return CoordinatorConfig.model_validate_json((root / ".third/coordinator.json").read_text())


def publish(
    root: Path,
    github: GitHub,
    config: CoordinatorConfig,
    projects: dict,
    apply: bool,
    *,
    research_only: bool = False,
):
    existing = task_issues(github.issues(), config.operator)
    paths = json.loads((root / "research/catalog.json").read_text())["projects"]
    for project in projects.values():
        if research_only:
            break
        if project.id not in config.projects:
            continue
        relative = next(p for p in paths if json.loads((root / p).read_text())["id"] == project.id)
        report = LeanVerifier(root).verify(project, allow_open=True)
        proved = {r["task"] for r in report["tasks"]}
        if apply:
            github.labels()
        for task in project.ordered_tasks():
            key = f"{project.id}:{task.id}"
            if key in existing:
                print(f"Exists: #{existing[key]['number']} {key}")
                continue
            status = (
                "accepted"
                if task.id in proved
                else "blocked"
                if set(task.depends_on) - proved
                else "ready"
            )
            print(f"Publish {key}: {status}")
            if apply:
                issue = github.project_issue(
                    f"[Task] {task.title}",
                    issue_body(
                        project,
                        task.id,
                        relative,
                    ),
                )
                state = TaskState(status=status)
                github.comment(
                    issue["number"],
                    state_body(
                        key,
                        state,
                        "Pre-existing reduction checked at publication."
                        if status == "accepted"
                        else "Comment `/claim` to request this task once it is ready.",
                    ),
                )
                github.project_status(issue, status, None)
                print(issue["html_url"])
    programs = load_research(root)
    records = research_records(root, programs, config.repository)
    accepted = {
        f"{r['submission']['program']}:{r['submission']['task']}"
        for r in records
        if preparation_completed(r, programs[r["submission"]["program"]])
    }
    waiting = {
        f"{r['submission']['program']}:{r['submission']['task']}"
        for r in records
        if preparation_reviewed(r, programs[r["submission"]["program"]])
        and not preparation_completed(r, programs[r["submission"]["program"]])
    }
    if apply:
        github.labels()
    for program in programs.values():
        if program.id not in config.research_programs:
            continue
        for task in program.ordered_tasks():
            key = f"{program.id}:{task.id}"
            if key in existing:
                print(f"Exists: #{existing[key]['number']} {key}")
                continue
            status = (
                "reviewed"
                if key in accepted
                else "awaiting-author"
                if key in waiting
                else "blocked"
                if any(f"{program.id}:{dep}" not in accepted for dep in task.depends_on)
                else "ready"
            )
            print(f"Publish research {key}: {status}")
            if apply:
                issue = github.project_issue(
                    f"[Research] {task.title}", preparation_issue_body(program, task.id)
                )
                github.comment(
                    issue["number"],
                    state_body(
                        key,
                        TaskState(status=status),
                        "Research preparation; scientific question remains open. "
                        "Comment /claim when ready. No Lean installation needed.",
                    ),
                )
                github.project_status(issue, status, None)
                print(issue["html_url"])


def run_coordination(args) -> None:
    root = args.root.resolve()
    config = load_config(root)
    github = GitHub(config.repository)
    if args.command in {"available", "claim", "watch"}:
        participant(args, github, config)
        return
    if args.command == "publish":
        if github.actor() != config.operator:
            raise ValueError(f"publishing requires configured maintainer {config.operator}")
    elif config.runtime == "github-actions":
        if args.watch:
            raise ValueError("Actions coordination uses one cycle per job, not --watch")
        if args.apply:
            require_actions_context(config, os.environ)
    elif github.actor() != config.operator:
        raise ValueError(f"coordinator must run as configured operator {config.operator}")
    with laptop_lock(root):
        projects = load_catalog(root)
        base_sha = trusted_head(root, github)
        if args.command == "publish":
            publish(
                root,
                github,
                config,
                projects,
                args.apply,
                research_only=getattr(args, "research_only", False),
            )
            return
        count = args.cycles if args.watch else 1
        if count < 1 or count > 288:
            raise ValueError("cycles must be between 1 and 288")
        for index in range(count):
            if github.head() != base_sha:
                print("STOP: main advanced. Update the trusted checkout and restart.")
                return
            programs = load_research(root)
            coordinator = Coordinator(
                github,
                config,
                projects,
                root,
                base_sha,
                programs,
                research_records(root, programs, config.repository),
            )
            actions = coordinator.cycle(utc_now(), apply=args.apply, merge=args.merge)
            for action in actions:
                print(action, flush=True)
            if config.runtime == "github-actions" and any(
                "; merged." in action for action in actions
            ):
                # GITHUB_TOKEN merges do not emit ordinary push workflow runs.
                # Refresh dependencies from current main and explicitly check it.
                github.dispatch("ci.yml")
                github.dispatch("coordinator.yml")
            if index + 1 < count:
                time.sleep(config.poll_seconds)


def participant(args, github: GitHub, config: CoordinatorConfig) -> None:
    issues = task_issues(github.issues(), config.operator)
    if args.command == "watch":
        if not 1 <= args.cycles <= 288:
            raise ValueError("cycles must be between 1 and 288")
        for index in range(args.cycles):
            issue = github.api(github.repo(f"/issues/{args.issue}"))
            key = next((k for k, v in issues.items() if v["number"] == args.issue), None)
            if key is None:
                raise ValueError("not a managed task")
            _, state = read_state(key, github.comments(args.issue), config)
            if issue["state"] == "closed" or state.status in {
                "accepted",
                "reviewed",
                "blocked",
                "awaiting-author",
            }:
                print("STOP: task completed or unavailable; preserve your work in an update.")
                return
            if state.owner != github.actor():
                print("STOP: no confirmed claim for this account; wait or request another task.")
                return
            print(f"CONTINUE: #{args.issue}, owner {state.owner}", flush=True)
            if index + 1 < args.cycles:
                time.sleep(config.poll_seconds)
        return
    tasks = {
        f"{project.id}:{task.id}": task
        for project in (*load_catalog(args.root).values(), *load_research(args.root).values())
        for task in project.tasks
    }
    ready = []
    for key, issue in issues.items():
        _, state = read_state(key, github.comments(issue["number"]), config)
        if (
            key in tasks
            and state.status == "ready"
            and issue["state"] == "open"
            and not state.owner
        ):
            track = "preparation" if key.split(":")[0] in config.research_programs else "proof"
            if getattr(args, "track", "all") in {"all", track}:
                ready.append((key, issue))
    difficulty_order = {"starter": 0, "standard": 1, "advanced": 2}
    ready.sort(key=lambda item: (difficulty_order[tasks[item[0]].difficulty], item[1]["number"]))
    if args.command == "available":
        for key, issue in ready:
            print(
                f"#{issue['number']} [{tasks[key].difficulty}] {key}: "
                f"{issue['title']} {issue['html_url']}"
            )
    if args.command == "available" and not ready:
        print("No ready tasks. Claims may be pending or the coordinator may be offline.")
    if args.command == "claim":
        if args.next:
            if not ready:
                raise ValueError("no ready tasks")
            issue = ready[0][1]["number"]
        elif args.issue is not None and any(i["number"] == args.issue for i in issues.values()):
            issue = args.issue
        else:
            raise ValueError("use claim <issue> or claim --next")
        github.comment(issue, "/claim")
        print(f"Requested #{issue}. Wait for the coordinator's confirmed owner before working.")
