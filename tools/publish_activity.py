"""Trusted-main Actions entry point for the read-only website's coordination feed."""

import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from open_theoretical_physics.adapters.actions import require_actions_context
from open_theoretical_physics.adapters.activity_feed import publish_activity
from open_theoretical_physics.adapters.github import GitHub
from open_theoretical_physics.adapters.public_site import PublicGitHubSnapshot
from open_theoretical_physics.adapters.research_repository import load_research
from open_theoretical_physics.application import build_activity_snapshot
from open_theoretical_physics.catalog import load_catalog
from open_theoretical_physics.coordination import CoordinatorConfig


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    config = CoordinatorConfig.model_validate_json((root / ".third/coordinator.json").read_text())
    require_actions_context(config, os.environ)
    github = GitHub(config.repository)
    content = json.loads((root / "web/content.json").read_text())
    publications = PublicGitHubSnapshot(github, config).read(
        updated_at=datetime.now(UTC).isoformat(), proof_prs=content["proof_prs"]
    )
    snapshot = build_activity_snapshot(
        {**load_catalog(root), **load_research(root)},
        publications,
        repository=config.repository,
        revision=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
    )
    publish_activity(github, config, snapshot, os.environ)
    print(f"Published public activity at {snapshot['updated_at']}")


if __name__ == "__main__":
    main()
