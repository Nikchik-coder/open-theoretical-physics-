"""Build the static public site. Only --check can supply Lean verification evidence."""

import argparse
import hashlib
import json
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from open_theoretical_physics.adapters.github import GitHub
from open_theoretical_physics.adapters.lean import LeanVerifier
from open_theoretical_physics.adapters.public_site import PublicGitHubSnapshot, site_content
from open_theoretical_physics.adapters.research_repository import load_research, research_records
from open_theoretical_physics.adapters.static_site import render_static_index
from open_theoretical_physics.application import build_site_snapshot
from open_theoretical_physics.catalog import load_catalog
from open_theoretical_physics.coordination import CoordinatorConfig
from open_theoretical_physics.domain import SITE_FILES, SiteManifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the localhost research portal.")
    parser.add_argument(
        "--check", action="store_true", help="Run Lean before showing checked proofs"
    )
    parser.add_argument(
        "--github", action="store_true", help="Read published claims and merged PRs"
    )
    parser.add_argument("--release", action="store_true", help="Require checked, clean release")
    parser.add_argument("--preview", action="store_true", help="Keep the preview unindexed")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if args.release and (
        not args.check
        or not args.github
        or subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=no"], cwd=root, text=True
        ).strip()
    ):
        raise ValueError("release export requires --check --github and a clean committed tree")
    config = CoordinatorConfig.model_validate_json((root / ".third/coordinator.json").read_text())
    projects = load_catalog(root)
    programs = load_research(root)
    records = research_records(root, programs, config.repository)
    content = site_content(root)
    report = None
    if args.check:
        report = {
            "schema_version": "catalog-check/1",
            "projects": [LeanVerifier(root).verify(p, allow_open=True) for p in projects.values()],
        }
    generated_at = datetime.now(UTC).isoformat()
    publications = {}
    if args.github:
        publications = PublicGitHubSnapshot(GitHub(config.repository), config).read(
            updated_at=generated_at, proof_prs=content["proof_prs"]
        )
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    snapshot = build_site_snapshot(
        projects,
        report,
        publications,
        content,
        toolchain=(root / "lean/lean-toolchain").read_text().strip(),
        generated_at=generated_at,
        revision=revision,
        repository=config.repository,
        research_programs=programs,
        research_records=records,
    )
    output = root / "web/dist"
    output.mkdir(parents=True, exist_ok=True)
    html = render_static_index((root / "web/index.html").read_text(), snapshot)
    if args.preview:
        html = html.replace("<head>", '<head>\n<meta name="robots" content="noindex, nofollow" />')
    (output / "index.html").write_text(html)
    for name in ("app.js", "research.js", "activity.js", "styles.css"):
        shutil.copy2(root / "web" / name, output / name)
    shutil.copytree(root / "web/assets/fonts", output / "assets/fonts", dirs_exist_ok=True)
    shutil.copy2(root / "web/assets/mark.svg", output / "assets/mark.svg")
    # Retire the former demonstration even when rebuilding into an existing dist.
    (output / "support.js").unlink(missing_ok=True)
    if (output / "assets/sponsors").exists():
        shutil.rmtree(output / "assets/sponsors")
    shutil.copy2(root / "join.txt", output / "join.txt")
    (output / "data.json").write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n")
    (output / ".nojekyll").touch()
    if args.release:
        manifest = SiteManifest(
            schema_version="site-release/1",
            repository=config.repository,
            revision=revision,
            files={
                path: hashlib.sha256((output / path).read_bytes()).hexdigest()
                for path in sorted(SITE_FILES)
            },
        )
        (output / "site-manifest.json").write_text(manifest.model_dump_json(indent=2) + "\n")
    else:
        (output / "site-manifest.json").unlink(missing_ok=True)
    print(f"Built {output}: {snapshot['counts']}; verification: {snapshot['verification']}")


if __name__ == "__main__":
    main()
