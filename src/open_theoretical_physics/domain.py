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
