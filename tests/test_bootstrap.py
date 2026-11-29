import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("existing,correct", [(True, True), (False, True), (True, False)])
def test_bootstrap_uses_locked_revision_and_preserves_mismatched_checkout(
    tmp_path, existing, correct
):
    (tmp_path / "tools").mkdir()
    (tmp_path / "lean").mkdir()
    shutil.copy(ROOT / "tools/bootstrap.sh", tmp_path / "tools/bootstrap.sh")
    shutil.copy(ROOT / "lean/lake-manifest.json", tmp_path / "lean/lake-manifest.json")
    manifest = json.loads((tmp_path / "lean/lake-manifest.json").read_text())
    mathlib = next(p for p in manifest["packages"] if p["name"] == "mathlib")
    if existing:
        (tmp_path / "lean/.lake/packages/mathlib").mkdir(parents=True)
    binaries = tmp_path / "bin"
    binaries.mkdir()
    calls = tmp_path / "calls.jsonl"
    stub = """#!/usr/bin/env python3
import json, os, pathlib, subprocess, sys
name = pathlib.Path(sys.argv[0]).name
args = sys.argv[1:]
with open(os.environ["OTP_SETUP_CALLS"], "a") as log:
    log.write(json.dumps([name, *args])+"\\n")
if name == "uv" and args == ["run", "python", "-"]:
    sys.exit(subprocess.call([sys.executable, "-"]))
if name == "git" and args[-2:] == ["rev-parse", "HEAD"]:
    print(os.environ["OTP_SETUP_REVISION"])
"""
    for name in ("git", "uv", "lake", "lean"):
        script = binaries / name
        script.write_text(stub)
        script.chmod(0o755)
    env = {
        **os.environ,
        "PATH": str(binaries) + os.pathsep + os.environ["PATH"],
        "OTP_SETUP_CALLS": str(calls),
        "OTP_SETUP_REVISION": mathlib["rev"] if correct else "unexpected-revision",
        "BASH_COMPAT": "3.2",
    }
    result = subprocess.run(
        ["bash", "tools/bootstrap.sh"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
    )
    commands = [json.loads(line) for line in calls.read_text().splitlines()]
    if not correct:
        assert result.returncode != 0
        assert "differs from the lockfile" in result.stderr
        assert not any(c[0] == "lake" for c in commands)
        assert not any("reset" in c or "checkout" in c for c in commands)
    else:
        assert result.returncode == 0, result.stderr
        assert ["uv", "sync", "--locked"] in commands
        assert ["uv", "run", "third", "check", "--catalog", "--allow-open"] in commands
        if not existing:
            assert [
                "git",
                "-C",
                "lean/.lake/packages/mathlib",
                "fetch",
                "--depth",
                "1",
                "origin",
                mathlib["rev"],
            ] in commands
