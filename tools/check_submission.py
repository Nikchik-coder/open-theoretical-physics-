"""Trusted-base policy for a proof PR; do not execute this from the PR branch."""

import argparse
import re
import subprocess
from pathlib import Path

from open_theoretical_physics.catalog import load_catalog


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--base", required=True)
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
    for status, name in zip(diff[0::2], diff[1::2], strict=False):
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
