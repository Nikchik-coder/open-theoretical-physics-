"""Pure rules for laptop coordination. No GitHub calls or model execution."""

import re
from datetime import UTC, datetime, timedelta

from pydantic import Field

from open_theoretical_physics.adapters.lean import lint_source
from open_theoretical_physics.catalog import proof_path
from open_theoretical_physics.domain import Project, Record


class CoordinatorConfig(Record):
    repository: str = Field(pattern=r"^[\w.-]+/[\w.-]+$")
    operator: str = Field(pattern=r"^[\w-]+$")
    projects: tuple[str, ...]
    inactivity_hours: int = Field(default=24, ge=1, le=168)
    maximum_claim_hours: int = Field(default=72, ge=1, le=336)
    max_claims_per_user: int = Field(default=1, ge=1, le=5)
    poll_seconds: int = Field(default=300, ge=60)


class TaskState(Record):
    status: str = "ready"
    owner: str | None = None
    claimed_at: str | None = None
    handled: tuple[int, ...] = ()
    accepted_pr: int | None = None


def timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def expired(
    state: TaskState, comments: list[dict], now: datetime, config: CoordinatorConfig
) -> bool:
    if not state.owner or not state.claimed_at:
        return False
    start = timestamp(state.claimed_at)
    activity = [start]
    for comment in comments:
        if comment["user"]["login"] == state.owner:
            activity.append(timestamp(comment["created_at"]))
    return now - max(activity) >= timedelta(
        hours=config.inactivity_hours
    ) or now - start >= timedelta(hours=config.maximum_claim_hours)


def command(body: str) -> tuple[str, str] | None:
    first = body.strip().splitlines()[0] if body.strip() else ""
    match = re.fullmatch(r"/(claim|release|update)(?:\s+(.*))?", first)
    return (match[1], match[2] or "") if match else None


def validate_reference(body: str, issue: int) -> None:
    if not re.search(rf"\bRefs\s+#{issue}\b", body, re.I):
        raise ValueError("PR must reference its task with Refs #<issue>")
    if re.search(
        r"\b(?:close[sd]?|fix(?:es|ed)?|resolve[sd]?)\s*:?\s*"
        r"(?:#|[\w.-]+/[\w.-]+#|https://github\.com/)",
        body,
        re.I,
    ):
        raise ValueError("use Refs only; automatic Issue-closing keywords are not allowed")


def state_body(key: str, state: TaskState, message: str) -> str:
    return (
        f"<!-- otp-state:{key} -->\n"
        + "```json\n"
        + state.model_dump_json()
        + "\n```\n\n"
        + message
        + "\n\nLean acceptance and expert physics review are separate."
    )


def read_state(key: str, comments: list[dict], operator: str) -> tuple[int | None, TaskState]:
    for comment in comments:
        if comment["user"]["login"] != operator:
            continue
        pattern = rf"\A<!-- otp-state:{re.escape(key)} -->\n```json\n([^\n]+)\n```"
        if match := re.search(pattern, comment["body"]):
            return comment["id"], TaskState.model_validate_json(match[1])
    return None, TaskState()


def submission_tasks(
    files: list[dict], projects: dict[str, Project], issue_numbers: dict[str, int], author: str
) -> list[tuple[str, str]]:
    """Auto-merge only new designated proofs with correctly attributed attempt records."""
    targets = {proof_path(t.proof_module): (p.id, t.id) for p in projects.values() for t in p.tasks}
    found = []
    for file in files:
        name = file["filename"]
        if file["status"] != "added" or file.get("previous_filename"):
            raise ValueError("automatic merging accepts additions only")
        if name in targets:
            found.append(targets[name])
        elif not re.fullmatch(rf"attempts/[0-9]+-{re.escape(author)}-[0-9]+/result\.md", name):
            raise ValueError(f"protected or unrelated file: {name}")
    if len(found) != 1:
        raise ValueError("submit exactly one designated task per automatic proof PR")
    key = ":".join(found[0])
    issue = issue_numbers.get(key)
    if issue is None:
        raise ValueError("task has not been published")
    attempts = [f["filename"] for f in files if f["filename"].startswith("attempts/")]
    if not attempts or any(not a.startswith(f"attempts/{issue}-{author}-") for a in attempts):
        raise ValueError("attempt record must match the task Issue and PR author")
    return found


def verified_task(report: dict, project: Project, task_id: str) -> bool:
    task = next(t for t in project.tasks if t.id == task_id)
    for result in report.get("projects", []):
        if result.get("project") == project.id:
            return any(
                t.get("task") == task_id
                and t.get("target") == task.target
                and t.get("declaration") == task.proof_declaration
                and t.get("status") == "lean-checked"
                for t in result.get("tasks", [])
            )
    return False


def validate_proof_sources(files: list[dict], read_source) -> None:
    for file in files:
        if file["filename"].endswith(".lean"):
            lint_source(read_source(file["filename"]))


def utc_now() -> datetime:
    return datetime.now(UTC)
