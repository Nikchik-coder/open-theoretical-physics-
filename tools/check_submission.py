"""Trusted-base policy for a proof PR; do not execute this from the PR branch."""

import argparse
import re
import subprocess
from pathlib import Path

from open_theoretical_physics.adapters.research_repository import (
    load_research,
    read_record,
    research_records,
    validate_submission,
)
from open_theoretical_physics.catalog import load_catalog
from open_theoretical_physics.domain import ResearchSubmission
from open_theoretical_physics.local_coordination import load_config


def check_preparation(
    candidate: Path, trusted: Path, changes: list[tuple[str, str]], author: str, body: str
) -> None:
    programs = load_research(trusted)
    submissions = []
    for status, name in changes:
        if status != "A":
            raise ValueError("research submissions add new attempts; preserve previous artifacts")
        if name.startswith("research/submissions/") and name.endswith(".json"):
            submission = ResearchSubmission.model_validate_json(
                read_record(candidate, name, "research/submissions")
            )
            validate_submission(submission, programs)
            if submission.author != author or submission.path != name:
                raise ValueError("research artifact must match the PR author and path")
            submissions.append(submission)
        elif not re.fullmatch(rf"attempts/[0-9]+-{re.escape(author)}-[0-9]+/result\.md", name):
            raise ValueError(f"protected or unrelated research submission path: {name}")
        if (candidate / name).is_symlink():
            raise ValueError("research artifacts cannot be symlinks")
    if len(submissions) != 1:
        raise ValueError("submit one research attempt per PR")
    from open_theoretical_physics.coordination import validate_reference

    refs = re.findall(r"\bRefs\s+#([0-9]+)\b", body, re.I)
    if len(refs) != 1:
        raise ValueError("research PR must contain one Refs #<task-issue>")
    validate_reference(body, int(refs[0]))
    if not any(name.startswith(f"attempts/{refs[0]}-{author}-") for _, name in changes):
        raise ValueError("research submission needs an attributed attempt record for its Issue")
    research_records(candidate, programs, load_config(trusted).repository)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--author", default="")
    parser.add_argument("--pr-body", default="")
    args = parser.parse_args()
    trusted = Path(__file__).resolve().parents[1]
    projects = load_catalog(trusted)
    allowed = {
        "lean/" + task.proof_module.replace(".", "/") + ".lean"
        for project in projects.values()
        for task in project.tasks
    }
    diff = (
        subprocess.check_output(
            ["git", "diff", "--name-status", "--no-renames", "-z", args.base, "HEAD"],
            cwd=args.candidate,
        )
        .decode()
        .split("\0")
    )
    errors = []
    changes = list(zip(diff[0::2], diff[1::2], strict=False))
    if any(name.startswith("research/submissions/") for _, name in changes):
        check_preparation(args.candidate, trusted, changes, args.author, args.pr_body)
        print("Research schema accepted; substantive review and maintainer merge required.")
        return
    for status, name in changes:
        attempt = re.fullmatch(r"attempts/[0-9]+-[A-Za-z0-9-]+-[0-9]+/result\.md", name)
        if status not in {"A", "M"} or (name not in allowed and not attempt):
            errors.append(f"{status} {name}")
        path = args.candidate / name
        if path.is_symlink():
            errors.append(f"symbolic links are not proof artifacts: {name}")
    if errors:
        raise SystemExit("Proof PR changes protected or unrelated files:\n" + "\n".join(errors))
    print("Proof submission paths accepted against the trusted base catalog.")


if __name__ == "__main__":
    main()
