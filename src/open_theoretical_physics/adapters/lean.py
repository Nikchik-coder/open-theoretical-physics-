"""Lean build, exact-target guards, and transitive axiom audit."""

import hashlib
import os
import re
import subprocess
import tempfile
from pathlib import Path

from open_theoretical_physics.adapters.proof_sandbox import sandbox_command
from open_theoretical_physics.domain import ALLOWED_AXIOMS, Project

FORBIDDEN = re.compile(
    r"\b(sorry|admit|axiom|native_decide|unsafe|implemented_by|extern|partial|"
    r"opaque|macro\w*|elab\w*|syntax\w*|notation\w*|infix\w*|prefix|postfix|"
    r"initialize|builtin_initialize|run_cmd|run_tac|run_elab|by_elab|attribute|"
    r"declare_\w*|meta|IO|Lean)\b"
    r"|debug\.skipKernelTC|(?m:^\s*#)"
)


def strip_comments(source: str) -> str:
    """Handle Lean's nested block comments without mistaking docstrings for code."""
    out: list[str] = []
    index, depth = 0, 0
    while index < len(source):
        if source.startswith("/-", index):
            depth += 1
            index += 2
        elif depth and source.startswith("-/", index):
            depth -= 1
            index += 2
        elif not depth and source.startswith("--", index):
            newline = source.find("\n", index)
            index = len(source) if newline < 0 else newline
        else:
            if not depth:
                out.append(source[index])
            elif source[index] == "\n":
                out.append("\n")
            else:
                out.append(" ")
            index += 1
    if depth:
        raise ValueError("unterminated Lean comment")
    return "".join(out)


def audit_axioms(output: str, declaration: str) -> list[str]:
    name = re.escape(declaration)
    if re.search(rf"'{name}' does not depend on any axioms", output):
        return []
    report = re.search(rf"'{name}' depends on axioms:\s*\[([^]]*)\]", output, re.S)
    if not report:
        raise ValueError(f"missing axiom report: {declaration}")
    axioms = sorted({part.strip() for part in report[1].split(",") if part.strip()})
    if forbidden := set(axioms) - ALLOWED_AXIOMS:
        raise ValueError(f"{declaration}: forbidden axioms: {', '.join(sorted(forbidden))}")
    return axioms


def lint_source(source: str) -> None:
    """Reject execution-oriented Lean constructs before any compilation."""
    code = strip_comments(source)
    if match := FORBIDDEN.search(code):
        raise ValueError(f"forbidden Lean construct {match[0]}")
    if '"' in code or "\x00" in code:
        raise ValueError("Lean proof files cannot contain strings or NUL bytes")
    for line in code.splitlines():
        if line.strip().startswith("import "):
            for module in line.strip().split()[1:]:
                if not module.startswith(("Mathlib.", "OpenTheoreticalPhysics.")):
                    raise ValueError(f"unapproved import: {module}")
    for match in re.finditer(r"\bset_option\s+([^\s]+)\s+([^\s]+)", code):
        if match[1] not in {"maxHeartbeats", "maxRecDepth", "synthInstance.maxHeartbeats"}:
            raise ValueError(f"unapproved Lean option: {match[1]}")
        if not match[2].isdigit():
            raise ValueError("Lean resource options must be numeric")


class LeanVerifier:
    def __init__(self, root: Path, *, timeout: int = 600) -> None:
        self.root = root.resolve()
        self.lean_root = self.root / "lean"
        self.timeout = timeout
        self.isolated = os.environ.get("OTP_LEAN_ISOLATE") == "1"

    def _run(self, arguments: list[str]) -> str:
        if self.isolated:
            arguments = sandbox_command(arguments, self.lean_root)
        try:
            process = subprocess.run(
                arguments,
                cwd=self.lean_root,
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise ValueError(f"Lean infrastructure error: {error}") from error
        if process.returncode:
            raise ValueError(
                f"Lean check failed:\n{process.stdout[-8000:]}{process.stderr[-8000:]}"
            )
        return process.stdout + process.stderr

    def _file(self, relative: str) -> Path:
        path = (self.root / relative).resolve()
        if Path(relative).is_absolute() or not path.is_relative_to(self.root):
            raise ValueError(f"path escapes repository: {relative}")
        return path

    def verify(self, project: Project, *, allow_open: bool = False) -> dict:
        for pin in project.pinned_files:
            path = self._file(pin.path)
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != pin.sha256:
                raise ValueError(f"approved statement/model changed: {pin.path}")
        for path in (self.lean_root / "OpenTheoreticalPhysics").rglob("*.lean"):
            try:
                lint_source(path.read_text())
            except ValueError as error:
                raise ValueError(f"{path.relative_to(self.root)}: {error}") from error
        checked, missing, imports, guards = [], [], {project.witness_module}, []
        for task in project.ordered_tasks():
            path = self.lean_root / (task.proof_module.replace(".", "/") + ".lean")
            if not path.is_file():
                missing.append(task.id)
                continue
            if set(task.depends_on) & set(missing):
                raise ValueError(f"{task.id}: proof exists but a dependency is missing")
            imports.add(task.proof_module)
            guards.extend(
                [
                    f"example : _root_.{task.target} := _root_.{task.proof_declaration}",
                    f"#print axioms {task.proof_declaration}",
                ]
            )
            checked.append(task)
        if missing and not allow_open:
            raise ValueError(f"unproved tasks: {', '.join(missing)}")
        self._run(["lake", "build", *sorted(imports)])
        content = "\n".join([*(f"import {module}" for module in sorted(imports)), "", *guards])
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".lean", dir=self.lean_root, encoding="utf-8"
        ) as audit:
            audit.write(content)
            audit.flush()
            output = self._run(["lake", "env", "lean", audit.name])
        task_results = [
            {
                "task": task.id,
                "target": task.target,
                "declaration": task.proof_declaration,
                "axioms": audit_axioms(output, task.proof_declaration),
                "status": "lean-checked",
            }
            for task in checked
        ]
        return {
            "schema_version": "lean-check/1",
            "project": project.id,
            "toolchain": (self.lean_root / "lean-toolchain").read_text().strip(),
            "tasks": task_results,
            "open_tasks": missing,
            "goal": "lean-checked" if project.goal_task in {t.id for t in checked} else "open",
            "expert_review": project.expert_review,
            "scope": "Exact targets under listed assumptions; no empirical verdict.",
        }
