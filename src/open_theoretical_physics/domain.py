"""Formal targets and research preparation contracts, without I/O."""

from typing import Annotated, Literal, Protocol, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Identifier = Annotated[Text, StringConstraints(pattern=r"^[a-z][a-z0-9-]*$")]
LeanName = Annotated[
    Text, StringConstraints(pattern=r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)+$")
]
Sha256 = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
GitRevision = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{40}$")]
Texts = Annotated[tuple[Text, ...], Field(min_length=1)]
ALLOWED_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})
SITE_FILES = frozenset(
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


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SiteManifest(Record):
    schema_version: Literal["site-release/1"]
    repository: Text
    revision: Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{40}$")]
    files: dict[str, Sha256]

    @model_validator(mode="after")
    def check_files(self) -> Self:
        if set(self.files) != SITE_FILES:
            raise ValueError("site release must contain exactly the allowlisted static files")
        return self


Login = Annotated[Text, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9-]{0,38}$")]
HttpsUrl = Annotated[Text, StringConstraints(pattern=r"^https://[^\s<>\"']+$")]


def ordered_graph(items):
    """Validate a finite dependency graph and return a stable topological order."""
    remaining = {item.id: item for item in items}
    if len(remaining) != len(items):
        raise ValueError("duplicate task or step ID")
    for item in items:
        if set(item.depends_on) - remaining.keys():
            raise ValueError(f"{item.id}: unknown dependency")
        if len(set(item.depends_on)) != len(item.depends_on):
            raise ValueError(f"{item.id}: duplicate dependency")
    done, result = set(), []
    while remaining:
        ready = [item for item in remaining.values() if set(item.depends_on) <= done]
        if not ready:
            raise ValueError("task or step graph must be acyclic")
        for item in ready:
            result.append(item)
            done.add(item.id)
            del remaining[item.id]
    return tuple(result)


class ResearchSource(Record):
    title: Text
    url: HttpsUrl
    version: Text
    relevance: Text


class DeepResearchBrief(Record):
    question: Text
    decision_to_inform: Text
    search_scope: Texts
    stopping_rule: Text


class PreparationTask(Record):
    id: Identifier
    title: Text
    kind: Literal["formulation", "decomposition", "investigation", "reproduction", "deep-research"]
    difficulty: Literal["starter", "standard", "advanced"] = "advanced"
    depends_on: tuple[Identifier, ...] = ()
    milestone: Text
    deliverable: Text
    acceptance_criteria: Texts
    reviewer: Login
    research_brief: DeepResearchBrief | None = None

    @model_validator(mode="after")
    def check_research_brief(self) -> Self:
        if (self.kind == "deep-research") != (self.research_brief is not None):
            raise ValueError("only deep-research tasks require a bounded research brief")
        return self


class ResearchIntake(Record):
    researcher: Login
    source_issue: int = Field(ge=1)
    decomposition_route: Literal["author-provided", "assisted"]


class ResearchProgram(Record):
    schema_version: Literal["research-program/1"]
    id: Identifier
    version: int = Field(ge=1)
    title: Text
    question: Text
    scope: Text
    known: Texts
    uncertainties: Texts
    sources: Annotated[tuple[ResearchSource, ...], Field(min_length=1)]
    tasks: Annotated[tuple[PreparationTask, ...], Field(min_length=1)]
    intake: ResearchIntake | None = None
    # Research preparation can never certify or resolve a scientific question.
    scientific_status: Literal["open"] = "open"

    @model_validator(mode="after")
    def check_graph(self) -> Self:
        ordered_graph(self.tasks)
        if self.intake and not any(t.kind == "decomposition" for t in self.tasks):
            raise ValueError("researcher intake needs a decomposition milestone")
        if self.intake and any(
            t.kind == "decomposition" and t.reviewer == self.intake.researcher for t in self.tasks
        ):
            raise ValueError(
                "decomposition reviewer must be independent of the originating researcher"
            )
        return self

    def ordered_tasks(self) -> tuple[PreparationTask, ...]:
        return ordered_graph(self.tasks)


class ProposedStep(Record):
    id: Identifier
    statement: Text
    assumptions: tuple[Text, ...]
    depends_on: tuple[Identifier, ...]
    why_useful: Text
    remaining_difficulty: Text


class ResearchFinding(Record):
    statement: Text
    evidence_kind: Literal[
        "reported-result",
        "numerical-evidence",
        "conjecture",
        "negative-finding",
        "open-question",
        "proposed-route",
    ]
    source_urls: Annotated[tuple[HttpsUrl, ...], Field(min_length=1)]
    applicability: Text
    limitations: Text


class DeepResearchReport(Record):
    search_log: Texts
    findings: Annotated[tuple[ResearchFinding, ...], Field(min_length=1)]
    synthesis: Text
    recommendation: Text


class ResearchSubmission(Record):
    schema_version: Literal["research-submission/1"]
    program: Identifier
    program_version: int = Field(ge=1)
    task: Identifier
    author: Login
    attempt: int = Field(ge=1)
    agent: Text
    summary: Text
    artifact: Text
    assumptions: Texts
    scope_changes: Text
    sources: Annotated[tuple[ResearchSource, ...], Field(min_length=1)]
    steps: tuple[ProposedStep, ...] = ()
    unresolved: Texts
    alternatives: Texts
    supersedes: tuple[Text, ...] = ()
    research_report: DeepResearchReport | None = None

    @model_validator(mode="after")
    def check_steps(self) -> Self:
        ordered_graph(self.steps)
        return self

    @property
    def path(self) -> str:
        return f"research/submissions/{self.program}/{self.task}/{self.author}-{self.attempt}.json"


class ResearchReviewPacket(Record):
    schema_version: Literal["maintainer-review-packet/1"] = "maintainer-review-packet/1"
    authority: Literal["draft-only"] = "draft-only"
    repository: Text
    submission_path: Text
    submission_sha256: Sha256
    program_sha256: Sha256
    program: ResearchProgram
    submission: ResearchSubmission
    pull_number: int | None = Field(default=None, gt=0)
    pull_head: GitRevision | None = None
    attempt_record: Text | None = None

    @model_validator(mode="after")
    def check_target(self) -> Self:
        validate_research_submission(self.submission, {self.program.id: self.program})
        if self.submission_path != self.submission.path:
            raise ValueError("review packet path does not match the submission")
        task = next(t for t in self.program.tasks if t.id == self.submission.task)
        if task.reviewer == self.submission.author:
            raise ValueError("research review cannot be a self-review")
        if (self.pull_number is None) != (self.pull_head is None):
            raise ValueError("PR number and exact head revision are required together")
        return self


class ReviewSourceCheck(Record):
    url: HttpsUrl
    status: Literal["checked", "inaccessible", "not-checked"]
    finding: Text


class ResearchReviewDraft(Record):
    schema_version: Literal["maintainer-review-draft/1"] = "maintainer-review-draft/1"
    authority: Literal["draft-only"] = "draft-only"
    approval_required: Literal[True] = True
    repository: Text
    submission: Text
    submission_sha256: Sha256
    program_sha256: Sha256
    pull_number: int | None = Field(default=None, gt=0)
    pull_head: GitRevision | None = None
    reviewer: Login
    agent: Text
    recommendation: Literal["accepted", "changes-requested", "rejected", "needs-human-judgment"]
    rationale: Text
    scope_fidelity: Text
    non_circularity: Text
    assumptions_and_existence: Text
    interfaces_and_dependencies: Text
    usefulness: Text
    remaining_gaps: Text
    source_checks: Annotated[tuple[ReviewSourceCheck, ...], Field(min_length=1)]


def validate_review_draft(draft: ResearchReviewDraft, packet: ResearchReviewPacket) -> None:
    bindings = {
        "repository": packet.repository,
        "submission": packet.submission_path,
        "submission_sha256": packet.submission_sha256,
        "program_sha256": packet.program_sha256,
        "pull_number": packet.pull_number,
        "pull_head": packet.pull_head,
        "reviewer": next(
            t.reviewer for t in packet.program.tasks if t.id == packet.submission.task
        ),
    }
    if any(getattr(draft, field) != expected for field, expected in bindings.items()):
        raise ValueError("draft is stale or mismatches the exact artifact, contract or reviewer")
    checked_urls = [check.url for check in draft.source_checks]
    if len(checked_urls) != len(set(checked_urls)):
        raise ValueError("duplicate source checks")
    if {source.url for source in packet.submission.sources} - set(checked_urls):
        raise ValueError("account for every submission source, including inaccessible sources")


class ReviewGitHubReader(Protocol):
    def pulls(self) -> list[dict]: ...
    def pull(self, number: int) -> dict: ...
    def files(self, number: int) -> list[dict]: ...
    def source(self, sha: str, path: str) -> str: ...


class ResearchReview(Record):
    schema_version: Literal["research-review/1"]
    submission: Text
    submission_sha256: Sha256
    reviewer: Login
    decision: Literal["accepted", "changes-requested", "rejected", "superseded"]
    reference: HttpsUrl
    rationale: Text
    scope_fidelity: Text
    non_circularity: Text
    assumptions_and_existence: Text
    interfaces_and_dependencies: Text
    usefulness: Text
    remaining_gaps: Text


class ResearchApproval(Record):
    schema_version: Literal["research-approval/1"]
    submission: Text
    submission_sha256: Sha256
    researcher: Login
    decision: Literal["approved", "changes-requested", "withdrawn"]
    reference: HttpsUrl
    rationale: Text


def decomposition_approval_status(record: dict, program: ResearchProgram) -> str:
    """Scope agreement is distinct from independent contribution review."""
    submission = record["submission"]
    task = next(t for t in program.tasks if t.id == submission["task"])
    if program.intake is None or task.kind != "decomposition":
        return "not-required"
    approval = record.get("author_approval")
    if approval:
        return approval["decision"]
    if submission["author"] == program.intake.researcher:
        return "author-provided"
    return "awaiting-author"


def preparation_reviewed(record: dict, program: ResearchProgram) -> bool:
    submission = record["submission"]
    return bool(
        submission["program"] == program.id
        and submission["program_version"] == program.version
        and record["review"]
        and record["review"]["decision"] == "accepted"
    )


def preparation_completed(record: dict, program: ResearchProgram) -> bool:
    return preparation_reviewed(record, program) and decomposition_approval_status(
        record, program
    ) in {"not-required", "author-provided", "approved"}


def validate_research_submission(submission: ResearchSubmission, programs: dict) -> None:
    program = programs.get(submission.program)
    if program is None or submission.program_version != program.version:
        raise ValueError("submission must name the current program contract version")
    task = next((t for t in program.tasks if t.id == submission.task), None)
    if task is None:
        raise ValueError("submission names an unknown preparation task")
    if task.kind == "decomposition" and not submission.steps:
        raise ValueError("a decomposition needs explicit proposed steps")
    if task.kind == "deep-research" and submission.research_report is None:
        raise ValueError(
            "deep research needs a search log, evidenced findings and a recommendation"
        )
    if submission.research_report:
        sources = {source.url for source in submission.sources}
        for finding in submission.research_report.findings:
            if set(finding.source_urls) - sources:
                raise ValueError(
                    "research finding cites a source absent from the submission bibliography"
                )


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
