"""Fail-closed Linux isolation for Lean after pinned dependencies are fetched."""

import os
import shutil
from pathlib import Path


def sandbox_command(arguments: list[str], lean_root: Path) -> list[str]:
    bubblewrap, limits = shutil.which("bwrap"), shutil.which("prlimit")
    elan = Path(os.environ.get("ELAN_HOME", str(Path.home() / ".elan"))).resolve()
    if not bubblewrap or not limits or not (elan / "bin/lake").is_file():
        raise ValueError("isolated Lean needs bubblewrap, prlimit and the pinned elan installation")
    command = [
        limits,
        "--as=6442450944",
        "--cpu=600",
        "--fsize=268435456",
        "--nofile=1024",
        # RLIMIT_NPROC counts all processes/threads of this host user, including
        # desktop apps. Leave headroom while keeping a finite execution bound.
        "--nproc=4096",
        "--",
        bubblewrap,
        "--unshare-all",
        "--die-with-parent",
        "--new-session",
        "--clearenv",
        "--tmpfs",
        "/tmp",
        "--proc",
        "/proc",
        "--dev",
        "/dev",
    ]
    for name in ("/usr", "/bin", "/lib", "/lib64", "/etc/ld.so.cache", "/etc/alternatives"):
        if Path(name).exists():
            command.extend(["--ro-bind", name, name])
    command.extend(
        [
            "--ro-bind",
            str(elan),
            str(elan),
            "--bind",
            str(lean_root),
            str(lean_root),
            "--setenv",
            "ELAN_HOME",
            str(elan),
            "--setenv",
            "HOME",
            "/tmp",
            "--setenv",
            "PATH",
            f"{elan}/bin:/usr/bin:/bin",
            "--setenv",
            "LANG",
            "C.UTF-8",
            "--chdir",
            str(lean_root),
            "--",
            *arguments,
        ]
    )
    return command
