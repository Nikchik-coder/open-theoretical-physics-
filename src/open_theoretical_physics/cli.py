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
    publish.add_argument("--research-only", action="store_true")
    coordinate = commands.add_parser(
        "coordinate", help="Preview or run a trusted coordinator cycle"
    )
    coordinate.add_argument("--apply", action="store_true", help="Apply claims and status updates")
    coordinate.add_argument("--merge", action="store_true", help="Also merge eligible proof PRs")
    coordinate.add_argument("--watch", action="store_true")
    coordinate.add_argument("--cycles", type=int, default=12, help="Bound the polling session")
    available = commands.add_parser("available", help="List published ready tasks")
    available.add_argument("--track", choices=("all", "proof", "preparation"), default="all")
    claim = commands.add_parser("claim", help="Request a task through a GitHub comment")
    claim.add_argument("issue", type=int, nargs="?")
    claim.add_argument("--next", action="store_true")
    claim.add_argument("--track", choices=("all", "proof", "preparation"), default="all")
    watch = commands.add_parser("watch", help="Print STOP if a claim is no longer valid")
    watch.add_argument("issue", type=int)
    watch.add_argument("--cycles", type=int, default=12)
    research = commands.add_parser("research", help="Preparation contracts; no Lean setup needed")
    research_commands = research.add_subparsers(dest="research_command", required=True)
    for name in ("validate", "tasks", "schema"):
        research_commands.add_parser(name)
    research_commands.choices["schema"].add_argument(
        "--record",
        choices=("submission", "program", "review", "approval", "review-draft"),
        default="submission",
    )
    research_brief = research_commands.add_parser("brief")
    research_brief.add_argument("task", help="program:task")
    research_template = research_commands.add_parser("template")
    research_template.add_argument("task", help="program:task")
    research_template.add_argument("--author", required=True)
    review_queue = research_commands.add_parser("review-queue", help="Read-only maintainer queue")
    review_queue.add_argument("--github", action="store_true", help="Also inspect open PR metadata")
    review_queue.add_argument("--limit", type=int, choices=range(1, 26), default=10)
    review_brief = research_commands.add_parser(
        "review-brief", help="Exact-artifact draft review packet"
    )
    review_brief.add_argument("submission", nargs="?")
    review_brief.add_argument("--pull", type=int)
    review_brief.add_argument(
        "--template", action="store_true", help="Print an incomplete draft template"
    )
    review_check = research_commands.add_parser(
        "review-check", help="Check draft bindings, not review quality"
    )
    review_check.add_argument("draft", help="Path under .third/local/research-reviews/")
    review_check.add_argument("--markdown", action="store_true")
    args = parser.parse_args(argv)
    reader = JsonProjectRepository()
    source = str(args.root / args.project)
    try:
        if args.command == "research":
            from open_theoretical_physics.adapters.research_repository import (
                load_research,
                research_records,
            )
            from open_theoretical_physics.application import preparation_brief
            from open_theoretical_physics.domain import (
                ResearchApproval,
                ResearchProgram,
                ResearchReview,
                ResearchReviewDraft,
                ResearchSubmission,
            )
            from open_theoretical_physics.local_coordination import load_config

            programs = load_research(args.root)
            config = load_config(args.root)
            if args.research_command in {"review-queue", "review-brief", "review-check"}:
                from open_theoretical_physics.research_review_cli import run_research_review

                run_research_review(args, config.repository)
                return 0
            if args.research_command == "validate":
                records = research_records(args.root, programs, config.repository)
                print(
                    f"Valid research preparation: {len(programs)} programs, "
                    f"{len(records)} submissions. No scientific result verified."
                )
            elif args.research_command == "schema":
                model = {
                    "submission": ResearchSubmission,
                    "program": ResearchProgram,
                    "review": ResearchReview,
                    "approval": ResearchApproval,
                    "review-draft": ResearchReviewDraft,
                }[args.record]
                print(json.dumps(model.model_json_schema(), indent=2))
            elif args.research_command == "tasks":
                for program in programs.values():
                    for task in program.ordered_tasks():
                        print(f"{program.id}:{task.id} [{task.kind}] — {task.milestone}")
            else:
                program_id, separator, task_id = args.task.partition(":")
                if not separator or program_id not in programs:
                    raise ValueError("use a known program:task")
                program = programs[program_id]
                brief_text = preparation_brief(program, task_id)
                if args.research_command == "brief":
                    print(brief_text)
                else:
                    # Placeholders are intentionally incomplete; schema validation is not review.
                    print(
                        json.dumps(
                            {
                                "schema_version": "research-submission/1",
                                "program": program.id,
                                "program_version": program.version,
                                "task": task_id,
                                "author": args.author,
                                "attempt": 1,
                                "agent": "",
                                "summary": "",
                                "artifact": "",
                                "assumptions": [],
                                "scope_changes": "",
                                "sources": [],
                                "steps": [],
                                "unresolved": [],
                                "alternatives": [],
                                "supersedes": [],
                                **(
                                    {
                                        "research_report": {
                                            "search_log": [],
                                            "findings": [
                                                {
                                                    "statement": "",
                                                    "evidence_kind": "open-question",
                                                    "source_urls": [],
                                                    "applicability": "",
                                                    "limitations": "",
                                                }
                                            ],
                                            "synthesis": "",
                                            "recommendation": "",
                                        }
                                    }
                                    if next(t for t in program.tasks if t.id == task_id).kind
                                    == "deep-research"
                                    else {}
                                ),
                            },
                            indent=2,
                        )
                    )
            return 0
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
