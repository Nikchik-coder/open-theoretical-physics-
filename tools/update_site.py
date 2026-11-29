"""Standalone VPS updater. Downloads static files only; never executes repository code."""

import argparse
import hashlib
import json
import os
import re
import shutil
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

REPOSITORY = "Nikchik-coder/open-theoretical-physics-"
FILES = frozenset(
    {
        "index.html",
        "app.js",
        "activity.js",
        "research.js",
        "styles.css",
        "data.json",
        "join.txt",
        "assets/mark.svg",
        "assets/fonts/geist.ttf",
        "assets/fonts/geist-mono.ttf",
        "assets/fonts/OFL-Geist.txt",
        "assets/fonts/OFL-Geist-Mono.txt",
        ".nojekyll",
    }
)


def fetch(url: str, limit: int = 8_000_000) -> bytes:
    request = Request(url, headers={"User-Agent": "open-physics-static-updater/1"})
    with urlopen(request, timeout=30) as response:
        if not response.url.startswith("https://"):
            raise ValueError("download must remain HTTPS")
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("download exceeds size limit")
    return data


def branch(name: str) -> str:
    value = json.loads(fetch(f"https://api.github.com/repos/{REPOSITORY}/git/ref/heads/{name}"))
    sha = value["object"]["sha"]
    if not re.fullmatch(r"[a-f0-9]{40}", sha):
        raise ValueError("invalid branch commit")
    return sha


def validate_manifest(manifest: dict) -> None:
    if (
        set(manifest) != {"schema_version", "repository", "revision", "files"}
        or manifest["schema_version"] != "site-release/1"
        or manifest["repository"] != REPOSITORY
        or not re.fullmatch(r"[a-f0-9]{40}", manifest["revision"])
        or set(manifest["files"]) != FILES
        or any(not re.fullmatch(r"[a-f0-9]{64}", v) for v in manifest["files"].values())
    ):
        raise ValueError("invalid or non-allowlisted static release manifest")


def install_release(root: Path, manifest: dict, files: dict[str, bytes], build: str) -> bool:
    validate_manifest(manifest)
    if not re.fullmatch(r"[a-f0-9]{40}", build) or set(files) != FILES:
        raise ValueError("invalid release commit or file set")
    if sum(map(len, files.values())) > 30_000_000:
        raise ValueError("static release exceeds size limit")
    for path, digest in manifest["files"].items():
        if hashlib.sha256(files[path]).hexdigest() != digest:
            raise ValueError(f"release hash mismatch: {path}")
    data = json.loads(files["data.json"])
    if (
        data.get("revision") != manifest["revision"]
        or data.get("repository") != REPOSITORY
        or (data.get("verification") != "local-lean-check")
    ):
        raise ValueError("release does not identify its verified build")
    releases = root / "releases"
    releases.mkdir(parents=True, exist_ok=True)
    destination = releases / build
    if not destination.exists():
        stage = Path(tempfile.mkdtemp(prefix=".stage-", dir=releases))
        try:
            for name, content in files.items():
                path = stage / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
                path.chmod(0o644)
            (stage / "site-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
            for path in (stage, *(p for p in stage.rglob("*") if p.is_dir())):
                path.chmod(0o755)
            stage.rename(destination)
        finally:
            if stage.exists():
                shutil.rmtree(stage)
    current = root / "current"
    if current.is_symlink() and current.resolve() == destination.resolve():
        return False
    if current.exists() and not current.is_symlink():
        raise ValueError("current must be an updater-owned symlink")
    pending = root / ".next"
    pending.unlink(missing_ok=True)
    pending.symlink_to(destination.relative_to(root))
    if current.is_symlink():
        previous = root / ".previous-next"
        previous.unlink(missing_ok=True)
        previous.symlink_to(os.readlink(current))
        previous.replace(root / "previous")
    pending.replace(current)
    return True


def update(root: Path) -> str:
    build = branch("site-build")
    base = f"https://raw.githubusercontent.com/{REPOSITORY}/{build}"
    manifest = json.loads(fetch(f"{base}/site-manifest.json", 100_000))
    validate_manifest(manifest)
    if branch("main") != manifest["revision"]:
        return "Waiting for a verified build of current main."
    current = root / "current"
    if current.is_symlink() and current.resolve().name == build:
        return "Verified site already current."
    files = {name: fetch(f"{base}/{name}") for name in sorted(FILES)}
    if branch("main") != manifest["revision"]:
        return "Main advanced during download; keeping the previous verified site."
    install_release(root, manifest, files, build)
    return f"Installed verified source {manifest['revision']} (site build {build})."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    print(update(parser.parse_args().root.resolve()))
