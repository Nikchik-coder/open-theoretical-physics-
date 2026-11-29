"""Publish public coordination JSON to one isolated branch, never to main."""

import json
from collections.abc import Mapping

from open_theoretical_physics.adapters.actions import require_actions_context
from open_theoretical_physics.adapters.github import GitHub
from open_theoretical_physics.coordination import CoordinatorConfig


def publish_activity(
    github: GitHub, config: CoordinatorConfig, snapshot: dict, environment: Mapping[str, str]
) -> None:
    require_actions_context(config, environment)
    if (
        snapshot.get("schema_version") != "public-activity/1"
        or snapshot.get("repository") != config.repository
    ):
        raise ValueError("activity payload does not match the configured repository")
    content = json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n"
    if len(content.encode()) > 500_000:
        raise ValueError("activity payload exceeds 500 KB")
    # No configurable branch/path: event data can never redirect a privileged write.
    ref = "refs/heads/site-state"
    matches = github.api(github.repo("/git/matching-refs/heads/site-state"))
    previous = next((item["object"]["sha"] for item in matches if item["ref"] == ref), None)
    tree = github.api(
        github.repo("/git/trees"),
        "POST",
        {
            "tree": [
                {
                    "path": "activity.json",
                    "mode": "100644",
                    "type": "blob",
                    "content": content,
                }
            ]
        },
    )
    commit = github.api(
        github.repo("/git/commits"),
        "POST",
        {
            "message": "Update public coordination activity",
            "tree": tree["sha"],
            "parents": [previous] if previous else [],
        },
    )
    if previous:
        github.api(
            github.repo("/git/refs/heads/site-state"),
            "PATCH",
            {
                "sha": commit["sha"],
                "force": False,
            },
        )
    else:
        github.api(github.repo("/git/refs"), "POST", {"ref": ref, "sha": commit["sha"]})
