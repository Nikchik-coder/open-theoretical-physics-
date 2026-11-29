"""Publish an allowlisted artifact from successful main CI; no proof execution here."""

import os
from pathlib import Path

from open_theoretical_physics.adapters.github import GitHub
from open_theoretical_physics.adapters.site_release import publish_site
from open_theoretical_physics.local_coordination import load_config


def main():
    config = load_config(Path(__file__).resolve().parents[1])
    if (
        os.environ.get("GITHUB_ACTIONS") != "true"
        or os.environ.get("GITHUB_REPOSITORY") != config.repository
        or os.environ.get("GITHUB_REF") != "refs/heads/main"
        or os.environ.get("GITHUB_WORKFLOW_REF")
        != (f"{config.repository}/.github/workflows/site.yml@refs/heads/main")
    ):
        raise ValueError("site publisher requires its trusted-main Actions workflow")
    print(publish_site(GitHub(config.repository), int(os.environ["VERIFIED_RUN_ID"])))


if __name__ == "__main__":
    main()
