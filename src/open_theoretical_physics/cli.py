"""CLI composition root. No model calls, credentials, or automatic scientific acceptance."""

import argparse
import json
import sys
from pathlib import Path

from open_theoretical_physics.adapters.json_repository import JsonProjectRepository
from open_theoretical_physics.adapters.lean import LeanVerifier
from open_theoretical_physics.application import task_brief, verify_project
from open_theoretical_physics.domain import Project


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lean-first collaborative theoretical physics.")
    parser.add_argument("--project", default="research/project.json")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "tasks", "schema"):
        commands.add_parser(name)
    brief = commands.add_parser("brief")
    brief.add_argument("task")
    check = commands.add_parser("check")
    check.add_argument(
        "--allow-open",
        action="store_true",
        help="Check existing proofs; explicitly report unproved targets as open",
    )
    check.add_argument(
        "--approved-project",
        type=Path,
        help="Trusted base-branch project manifest for exact-target comparison",
    )
    check.add_argument("--catalog", action="store_true", help="Check every approved project")
    check.add_argument("--approved-root", type=Path)
    check.add_argument("--head-sha", default="local")
    check.add_argument("--base-sha", default="local")
    check.add_argument("--pr-number", type=int, default=0)
    publish = commands.add_parser("publish", help="Publish verified task contracts as Issues")
    publish.add_argument("--apply", action="store_true")
    coordinate = commands.add_parser(
        "coordinate", help="Preview or run a trusted coordinator cycle"
    )
    coordinate.add_argument("--apply", action="store_true", help="Apply claims and status updates")
    coordinate.add_argument("--merge", action="store_true", help="Also merge eligible proof PRs")
    coordinate.add_argument("--watch", action="store_true")
    coordinate.add_argument("--cycles", type=int, default=12, help="Bound the polling session")
    commands.add_parser("available", help="List published ready tasks")
    claim = commands.add_parser("claim", help="Request a task through a GitHub comment")
    claim.add_argument("issue", type=int, nargs="?")
    claim.add_argument("--next", action="store_true")
    watch = commands.add_parser("watch", help="Print STOP if a claim is no longer valid")
    watch.add_argument("issue", type=int)
    watch.add_argument("--cycles", type=int, default=12)
    args = parser.parse_args(argv)
    reader = JsonProjectRepository()
    source = str(args.root / args.project)
    try:
        if args.command in {"publish", "coordinate", "available", "claim", "watch"}:
            from open_theoretical_physics.local_coordination import run_coordination

            run_coordination(args)
            return 0
        if args.command == "check" and args.catalog:
            from open_theoretical_physics.catalog import load_catalog

            projects = load_catalog(args.root)
            if args.approved_root:
                if (args.root / "research/catalog.json").read_bytes() != (
                    args.approved_root / "research/catalog.json"
                ).read_bytes() or projects != load_catalog(args.approved_root):
                    raise ValueError("catalog differs from the trusted base")
            reports = [
                LeanVerifier(args.root).verify(p, allow_open=args.allow_open)
                for p in projects.values()
            ]
            print(
                json.dumps(
                    {
                        "schema_version": "catalog-check/1",
                        "head_sha": args.head_sha,
                        "base_sha": args.base_sha,
                        "pull_request": args.pr_number,
                        "projects": reports,
                    },
                    indent=2,
                )
            )
            return 0
        if args.command == "schema":
            print(json.dumps(Project.model_json_schema(), indent=2))
            return 0
        project = reader.load(source)
        if args.command == "validate":
            print(f"Valid task graph: {project.id}; {len(project.tasks)} tasks. Proofs not run.")
        elif args.command == "tasks":
            for task in project.ordered_tasks():
                print(f"{task.id} [{task.kind}] ← {', '.join(task.depends_on) or 'none'}")
        elif args.command == "brief":
            print(task_brief(project, args.task))
        else:
            if args.approved_project and project != reader.load(str(args.approved_project)):
                raise ValueError(
                    "project differs from the approved base; use a separate planning Issue"
                )
            result = verify_project(
                source, reader, LeanVerifier(args.root), allow_open=args.allow_open
            )
            print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
