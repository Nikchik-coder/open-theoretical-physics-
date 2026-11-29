from pathlib import Path

import pytest

from open_theoretical_physics.adapters.proof_sandbox import sandbox_command


def test_isolation_fails_closed_without_dependencies(monkeypatch, tmp_path):
    monkeypatch.setattr("shutil.which", lambda _: None)
    with pytest.raises(ValueError, match="isolated Lean needs"):
        sandbox_command(["lake", "build"], tmp_path)


def test_sandbox_hides_credentials_and_blocks_network(monkeypatch, tmp_path):
    elan = tmp_path / "elan"
    (elan / "bin").mkdir(parents=True)
    (elan / "bin/lake").touch()
    monkeypatch.setenv("ELAN_HOME", str(elan))
    monkeypatch.setattr("shutil.which", lambda name: f"/usr/bin/{name}")
    command = sandbox_command(["lake", "build"], tmp_path / "lean")
    assert "--unshare-all" in command and "--clearenv" in command
    assert "--as=6442450944" in command and "--cpu=600" in command
    assert str(Path.home() / ".ssh") not in command
    assert "GH_TOKEN" not in command
    assert command.count("--bind") == 1
    assert command[command.index("--bind") + 1] == str(tmp_path / "lean")
