"""Research use cases depend on narrow repository and verifier contracts."""

from typing import Protocol

from open_theoretical_physics.domain import Project


class ProjectReader(Protocol):
    def load(self, source: str) -> Project: ...


class ProofVerifier(Protocol):
    def verify(self, project: Project, *, allow_open: bool = False) -> dict: ...


def task_brief(project: Project, task_id: str) -> str:
    task = next((task for task in project.tasks if task.id == task_id), None)
    if task is None:
        raise ValueError(f"unknown task: {task_id}")
    lines = [
        f"Project: {project.title}",
        f"Question: {project.question}",
        f"Task: {task.id} — {task.title}",
        f"Kind: {task.kind}",
        f"Exact Lean target: {task.target}",
        f"Proof declaration: {task.proof_declaration}",
        f"Module: {task.proof_module}",
        f"Dependencies: {', '.join(task.depends_on) or 'none'}",
        "",
        "Physical assumptions:",
    ]
    lines.extend(
        f"- {a.id}: {a.description} ({a.lean_location})"
        for a in project.assumptions
        if a.id in task.assumptions
    )
    lines.extend(["", "Acceptance criteria:"])
    lines.extend(f"- {item}" for item in task.acceptance_criteria)
    lines.extend(
        [
            "",
            "Read research/STATE.md and the task's Issue before claiming work.",
            "Prove the exact target. Do not change pinned models or statements in a proof PR.",
            "Run: third check --catalog --allow-open (checks all available project proofs)",
            "Submit a PR with Refs #<task-issue> and an attempt record.",
            "Lean checking precedes expert review; no numerical or prose-only proof is accepted.",
        ]
    )
    return "\n".join(lines)


def verify_project(
    source: str, reader: ProjectReader, verifier: ProofVerifier, *, allow_open: bool = False
) -> dict:
    return verifier.verify(reader.load(source), allow_open=allow_open)
