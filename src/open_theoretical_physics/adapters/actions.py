"""Validate the trusted Actions entry point; never evaluate an event's issue text."""

from collections.abc import Mapping

from open_theoretical_physics.coordination import CoordinatorConfig


def require_actions_context(config: CoordinatorConfig, environment: Mapping[str, str]) -> None:
    expected = {
        "GITHUB_ACTIONS": "true",
        "GITHUB_REPOSITORY": config.repository,
        "GITHUB_REF": "refs/heads/main",
        "GITHUB_WORKFLOW_REF": (
            f"{config.repository}/.github/workflows/coordinator.yml@refs/heads/main"
        ),
    }
    if any(environment.get(key) != value for key, value in expected.items()):
        raise ValueError("writes require the trusted coordinator workflow on main")
    if (
        environment.get("GITHUB_EVENT_NAME")
        not in {
            "issue_comment",
            "pull_request_target",
            "workflow_run",
            "workflow_dispatch",
            "push",
            "schedule",
        }
        or not environment.get("GITHUB_RUN_ID", "").isdigit()
    ):
        raise ValueError("unsupported coordinator Actions context")
