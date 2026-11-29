"""Research use cases depend on narrow repository and verifier contracts."""

from typing import Protocol

from open_theoretical_physics.domain import Project, checked_report_tasks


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
        f"Difficulty: {task.difficulty}",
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
    if task.guidance:
        lines.extend(["", f"Starting point: {task.guidance}"])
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


def build_site_snapshot(
    projects: dict[str, Project],
    report: dict | None,
    publications: dict,
    content: dict,
    *,
    toolchain: str,
    generated_at: str,
    revision: str,
    repository: str,
) -> dict:
    """Produce a read-only public view without granting claims or scientific acceptance."""
    public_projects = []
    for project in projects.values():
        checked = checked_report_tasks(project, report, toolchain)
        material = content["projects"][project.id]
        tasks = []
        for task in project.ordered_tasks():
            published = publications.get("tasks", {}).get(f"{project.id}:{task.id}", {})
            status = "unpublished"
            if published:
                status = published["status"]
                if status == "accepted":
                    status = "unverified"
                elif set(task.depends_on) - checked.keys():
                    status = "blocked"
                elif status == "ready" and report is None:
                    status = "unverified"
            if task.id in checked:
                status = "lean-checked"
            tasks.append(
                {
                    **task.model_dump(mode="json"),
                    "status": status,
                    "issue": published.get("issue", material.get("task_issues", {}).get(task.id)),
                    "owner": published.get("owner"),
                    "accepted_pr": published.get("accepted_pr"),
                    "axioms": checked.get(task.id, {}).get("axioms"),
                    "proof_path": "lean/" + task.proof_module.replace(".", "/") + ".lean",
                    "brief_command": (
                        f"uv run third --project {material['manifest']} brief {task.id}"
                    ),
                }
            )
        public_projects.append(
            {
                **material,
                **project.model_dump(mode="json", exclude={"tasks", "pinned_files"}),
                "tasks": tasks,
                "checked_count": len(checked),
                "ready_count": sum(t["status"] == "ready" for t in tasks),
                "goal_status": "lean-checked" if project.goal_task in checked else "open",
            }
        )
    return {
        "schema_version": "public-site/1",
        "generated_at": generated_at,
        "revision": revision,
        "repository": repository,
        "toolchain": toolchain,
        "verification": "local-lean-check" if report is not None else "unavailable",
        "coordination_updated_at": publications.get("updated_at"),
        "projects": public_projects,
        "backlog": content["backlog"],
        "activity": publications.get("activity", []),
        "counts": {
            "projects": len(public_projects),
            "checked": sum(p["checked_count"] for p in public_projects),
            "ready": sum(p["ready_count"] for p in public_projects),
            "targets": sum(len(p["tasks"]) for p in public_projects),
        },
    }
