"""Validate and publish a verified main-CI site artifact without executing its contents."""

import base64
import hashlib
import io
import json
import stat
import zipfile

from open_theoretical_physics.domain import SITE_FILES, SiteManifest


def release_files(archive: bytes, repository: str, revision: str) -> dict[str, bytes]:
    if len(archive) > 20_000_000:
        raise ValueError("site artifact is oversized")
    with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
        members = bundle.infolist()
        names = [m.filename for m in members]
        if len(set(names)) != len(names) or set(names) != SITE_FILES | {"site-manifest.json"}:
            raise ValueError("site archive contains missing, duplicate or unexpected paths")
        if sum(m.file_size for m in members) > 30_000_000 or any(
            m.file_size > 8_000_000 or stat.S_ISLNK(m.external_attr >> 16) for m in members
        ):
            raise ValueError("site artifact contains oversized or symbolic-link entries")
        files = {name: bundle.read(name) for name in names}
    manifest = SiteManifest.model_validate_json(files["site-manifest.json"])
    if manifest.repository != repository or manifest.revision != revision:
        raise ValueError("site manifest does not match the verified repository and commit")
    for name, digest in manifest.files.items():
        if hashlib.sha256(files[name]).hexdigest() != digest:
            raise ValueError(f"site artifact hash mismatch: {name}")
    data = json.loads(files["data.json"])
    if (
        data.get("revision") != revision
        or data.get("repository") != repository
        or (data.get("verification") != "local-lean-check")
    ):
        raise ValueError("site data must identify the checked release")
    return files


def publish_site(github, run_id: int) -> str:
    run = github.api(github.repo(f"/actions/runs/{run_id}"))
    revision = run["head_sha"]
    if (
        run["path"] != ".github/workflows/ci.yml"
        or run["conclusion"] != "success"
        or run["event"] not in {"push", "workflow_dispatch"}
        or run["head_branch"] != "main"
        or run["repository"]["full_name"] != github.repository
        or (run.get("head_repository") or {}).get("full_name") != github.repository
    ):
        raise ValueError("site publication requires successful canonical CI on this main branch")
    if github.head() != revision:
        return "Skipped superseded main build."
    artifacts = github.api(github.repo(f"/actions/runs/{run_id}/artifacts"))["artifacts"]
    matches = [a for a in artifacts if a["name"] == "verified-site" and not a["expired"]]
    if len(matches) != 1 or matches[0]["size_in_bytes"] > 20_000_000:
        raise ValueError("expected exactly one size-bounded verified-site artifact")
    archive = github._request(github.repo(f"/actions/artifacts/{matches[0]['id']}/zip"))
    files = release_files(archive, github.repository, revision)
    entries = []
    for name, content in sorted(files.items()):
        blob = github.api(
            github.repo("/git/blobs"),
            "POST",
            {
                "content": base64.b64encode(content).decode(),
                "encoding": "base64",
            },
        )
        entries.append({"path": name, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    ref = "refs/heads/site-build"
    matches = github.api(github.repo("/git/matching-refs/heads/site-build"))
    previous = next((r["object"]["sha"] for r in matches if r["ref"] == ref), None)
    tree = github.api(github.repo("/git/trees"), "POST", {"tree": entries})
    commit = github.api(
        github.repo("/git/commits"),
        "POST",
        {
            "message": f"Publish verified site from {revision}",
            "tree": tree["sha"],
            "parents": [previous] if previous else [],
        },
    )
    if github.head() != revision:
        return "Skipped build superseded during publication."
    if previous:
        github.api(
            github.repo("/git/refs/heads/site-build"),
            "PATCH",
            {"sha": commit["sha"], "force": False},
        )
    else:
        github.api(github.repo("/git/refs"), "POST", {"ref": ref, "sha": commit["sha"]})
    return f"Published verified site from {revision}."
