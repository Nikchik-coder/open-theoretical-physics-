import hashlib
import io
import json
import runpy
import zipfile
from pathlib import Path

import pytest

from open_theoretical_physics.adapters.site_release import publish_site, release_files
from open_theoretical_physics.domain import SITE_FILES

ROOT = Path(__file__).resolve().parents[1]
UPDATER = runpy.run_path(str(ROOT / "tools/update_site.py"))
REPO = UPDATER["REPOSITORY"]
SHA = "a" * 40


def release():
    files = {name: b"static fixture" for name in SITE_FILES}
    files["data.json"] = json.dumps(
        dict(repository=REPO, revision=SHA, verification="local-lean-check")
    ).encode()
    manifest = dict(
        schema_version="site-release/1",
        repository=REPO,
        revision=SHA,
        files={name: hashlib.sha256(data).hexdigest() for name, data in files.items()},
    )
    return manifest, files


def archive(manifest, files):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as bundle:
        for name, data in files.items():
            bundle.writestr(name, data)
        bundle.writestr("site-manifest.json", json.dumps(manifest))
    return output.getvalue()


@pytest.mark.parametrize("mutation", ["path", "hash", "unverified", "revision"])
def test_publication_rejects_invalid_release(mutation):
    manifest, files = release()
    if mutation == "path":
        files["../escape"] = b"bad"
    elif mutation == "hash":
        files["app.js"] = b"altered"
    elif mutation == "unverified":
        files["data.json"] = b'{"verification":"unavailable"}'
        manifest["files"]["data.json"] = hashlib.sha256(files["data.json"]).hexdigest()
    else:
        manifest["revision"] = "b" * 40
    with pytest.raises(ValueError):
        release_files(archive(manifest, files), REPO, SHA)


def test_updater_installs_atomically_and_keeps_previous(tmp_path):
    manifest, files = release()
    assert set(UPDATER["FILES"]) == SITE_FILES
    assert UPDATER["install_release"](tmp_path, manifest, files, "b" * 40)
    first = (tmp_path / "current").resolve()
    assert (first / "index.html").read_bytes() == files["index.html"]
    assert UPDATER["install_release"](tmp_path, manifest, files, "c" * 40)
    assert (tmp_path / "previous").resolve() == first
    current = (tmp_path / "current").resolve()
    files["index.html"] = b"corrupt"
    with pytest.raises(ValueError, match="hash mismatch"):
        UPDATER["install_release"](tmp_path, manifest, files, "d" * 40)
    assert (tmp_path / "current").resolve() == current


def test_updater_rejects_manifest_paths_before_filesystem_changes(tmp_path):
    manifest, files = release()
    manifest["files"]["../../escape"] = "0" * 64
    with pytest.raises(ValueError):
        UPDATER["install_release"](tmp_path, manifest, files, "b" * 40)
    assert not list(tmp_path.iterdir())


class PublicationGateway:
    repository = REPO

    def __init__(self, **changes):
        self.run = dict(
            head_sha=SHA,
            path=".github/workflows/ci.yml",
            conclusion="success",
            event="push",
            head_branch="main",
            repository={"full_name": REPO},
            head_repository={"full_name": REPO},
        )
        self.run.update(changes)
        self.calls = []

    def repo(self, path):
        return path

    def api(self, path, *args):
        self.calls.append((path, args))
        if path == "/actions/runs/1":
            return self.run
        pytest.fail("untrusted run reached artifact or write API")

    def head(self):
        return SHA


@pytest.mark.parametrize(
    "change",
    [
        {"event": "pull_request"},
        {"head_branch": "feature"},
        {"path": ".github/workflows/forged.yml"},
        {"conclusion": "failure"},
        {"head_repository": {"full_name": "attacker/fork"}},
    ],
)
def test_publisher_requires_canonical_successful_current_main(change):
    gh = PublicationGateway(**change)
    with pytest.raises(ValueError):
        publish_site(gh, 1)
    assert len(gh.calls) == 1
