"""Lean-only research contracts and task dependency rules, without I/O."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Identifier = Annotated[Text, StringConstraints(pattern=r"^[a-z][a-z0-9-]*$")]
LeanName = Annotated[
    Text, StringConstraints(pattern=r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)+$")
]
Sha256 = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
Texts = Annotated[tuple[Text, ...], Field(min_length=1)]
ALLOWED_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Assumption(Record):
    id: Identifier
    description: Text
    lean_location: LeanName


class Task(Record):
    id: Identifier
    title: Text
    kind: Literal["proof", "reduction", "assembly"]
    difficulty: Literal["starter", "standard", "advanced"] = "standard"
    guidance: Text | None = None
    target: LeanName
    proof_module: LeanName
    proof_declaration: LeanName
    depends_on: tuple[Identifier, ...]
    assumptions: tuple[Identifier, ...]
    acceptance_criteria: Texts


class PinnedFile(Record):
    path: Text
    sha256: Sha256


class Project(Record):
    schema_version: Literal["lean-project/1"]
    id: Identifier
    title: Text
    question: Text
    classification: Literal["known-result", "open-problem"]
    goal_task: Identifier
    assumptions: tuple[Assumption, ...]
    pinned_files: Annotated[tuple[PinnedFile, ...], Field(min_length=1)]
    witness_module: LeanName
    tasks: Annotated[tuple[Task, ...], Field(min_length=1)]
    expert_review: Literal["pending", "endorsed", "challenged"] = "pending"
    expert_review_reference: Text | None = None

    @model_validator(mode="after")
    def check_graph(self) -> Self:
        tasks = {task.id: task for task in self.tasks}
        if len(tasks) != len(self.tasks):
            raise ValueError("duplicate task ID")
        if self.goal_task not in tasks:
            raise ValueError("goal_task must identify an existing task")
        assumption_ids = {assumption.id for assumption in self.assumptions}
        if len(assumption_ids) != len(self.assumptions):
            raise ValueError("duplicate assumption ID")
        if len({task.proof_declaration for task in self.tasks}) != len(self.tasks):
            raise ValueError("proof declarations must be unique")
        for task in self.tasks:
            if set(task.assumptions) - assumption_ids:
                raise ValueError(f"{task.id}: unknown assumption")
            if set(task.depends_on) - tasks.keys():
                raise ValueError(f"{task.id}: unknown dependency")
            if len(task.depends_on) != len(set(task.depends_on)):
                raise ValueError(f"{task.id}: duplicate dependency")
        pending = {task.id: set(task.depends_on) for task in self.tasks}
        while pending:
            ready = {key for key, dependencies in pending.items() if not dependencies}
            if not ready:
                raise ValueError("task graph must be acyclic")
            pending = {key: deps - ready for key, deps in pending.items() if key not in ready}
        if self.expert_review != "pending" and not self.expert_review_reference:
            raise ValueError("expert review needs a public review reference")
        return self

    def ordered_tasks(self) -> tuple[Task, ...]:
        remaining = {task.id: task for task in self.tasks}
        done: set[str] = set()
        ordered = []
        while remaining:
            for task in tuple(remaining.values()):
                if set(task.depends_on) <= done:
                    ordered.append(task)
                    done.add(task.id)
                    del remaining[task.id]
        return tuple(ordered)


def checked_report_tasks(project: Project, report: dict | None, toolchain: str) -> dict:
    """Validate display evidence; Issue labels and proof-file existence are not evidence."""
    if report is None:
        return {}
    if report.get("schema_version") != "catalog-check/1":
        raise ValueError("expected a catalog verification report")
    matches = [r for r in report.get("projects", []) if r.get("project") == project.id]
    if len(matches) != 1:
        raise ValueError(f"missing or duplicate report for {project.id}")
    result = matches[0]
    if result.get("schema_version") != "lean-check/1" or result.get("toolchain") != toolchain:
        raise ValueError("verification report has the wrong schema or toolchain")
    tasks = {t.id: t for t in project.tasks}
    checked = {}
    for item in result.get("tasks", []):
        key = item.get("task")
        if key not in tasks or key in checked:
            raise ValueError("unknown or duplicate verified task")
        task = tasks[key]
        if (
            item.get("status") != "lean-checked"
            or item.get("target") != task.target
            or item.get("declaration") != task.proof_declaration
            or not isinstance(item.get("axioms"), list)
            or set(item["axioms"]) - ALLOWED_AXIOMS
        ):
            raise ValueError(f"invalid verification evidence for {project.id}:{key}")
        checked[key] = item
    if set(result.get("open_tasks", [])) != tasks.keys() - checked.keys():
        raise ValueError("verification report does not account for every task")
    return checked
