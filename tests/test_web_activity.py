"""Run browser-independent public-feed behavior checks when Node is available."""

import shutil
import subprocess
from pathlib import Path

import pytest


def test_activity_browser_contract():
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is optional for the static site's browser behavior checks")
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [node, "tests/web_activity.mjs"], cwd=root, capture_output=True, text=True, timeout=30
    )
    assert result.returncode == 0, result.stdout + result.stderr
