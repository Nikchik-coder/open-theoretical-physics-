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
    args = parser.parse_args(argv)
    reader = JsonProjectRepository()
    source = str(args.root / args.project)
    try:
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
