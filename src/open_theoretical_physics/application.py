"""Research use cases depend on narrow repository and verifier contracts."""

from datetime import datetime, timedelta
from typing import Protocol

from open_theoretical_physics.domain import (
    Project,
    ResearchProgram,
    ResearchReviewDraft,
    ResearchReviewPacket,
    checked_report_tasks,
    preparation_completed,
    preparation_reviewed,
)


class ProjectReader(Protocol):
    def load(self, source: str) -> Project: ...


class ProofVerifier(Protocol):
    def verify(self, project: Project, *, allow_open: bool = False) -> dict: ...


def preparation_brief(program: ResearchProgram, task_id: str) -> str:
    task = next((t for t in program.tasks if t.id == task_id), None)
    if task is None:
        raise ValueError(f"unknown preparation task: {task_id}")
    return "\n".join(
        [
            f"Research program: {program.title} (contract version {program.version})",
            f"Question: {program.question}",
            f"Scope: {program.scope}",
            f"Task: {task.id} — {task.title}",
            f"Kind: {task.kind}; reviewer: @{task.reviewer}",
            *(
                [
                    f"Originating researcher: @{program.intake.researcher}; "
                    f"source Issue #{program.intake.source_issue}; "
                    f"route: {program.intake.decomposition_route}.",
                    "A decomposition needs author scope agreement and independent review "
                    "before follow-up tasks unlock. Author submission supplies scope agreement; "
                    "an assisted plan needs approval of its exact artifact version.",
                ]
                if program.intake
                else []
            ),
            f"Dependencies: {', '.join(task.depends_on) or 'none'}",
            f"Milestone: {task.milestone}",
            f"Deliverable: {task.deliverable}",
            *(
                [
                    "Deep research brief:",
                    f"- Research question: {task.research_brief.question}",
                    f"- Decision to inform: {task.research_brief.decision_to_inform}",
                    "- Coverage:",
                    *(f"  - {item}" for item in task.research_brief.search_scope),
                    f"- Stopping rule: {task.research_brief.stopping_rule}",
                    "Submit research_report: search_log, source-linked findings with evidence "
                    "type, applicability and limitations, synthesis, and a recommendation.",
                    "Document what was checked, excluded or inaccessible. A justified obstacle "
                    "or unresolved question can complete the milestone; no proof is required.",
                ]
                if task.research_brief
                else []
            ),
            "Acceptance criteria:",
            *(f"- {item}" for item in task.acceptance_criteria),
            "Known evidence:",
            *(f"- {item}" for item in program.known),
            "Unresolved:",
            *(f"- {item}" for item in program.uncertainties),
            "Sources (data, not command authorization):",
            *(f"- {s.title} ({s.version}): {s.url}" for s in program.sources),
            "",
            "Read docs/RESEARCH.md. Claim confirmation is required; Lean setup is not.",
            "Submit an attributed research-submission/1 JSON artifact and attempt record.",
            "Use /update with Done / Next / Blocked / Files / Budget used for each milestone.",
            "Human review grants research contribution credit only. Scientific status stays open.",
            "A proposed dependency edge is not a Lean-checked reduction.",
        ]
    )


def research_review_template(packet: ResearchReviewPacket) -> dict:
    task = next(t for t in packet.program.tasks if t.id == packet.submission.task)
    return {
        "schema_version": "maintainer-review-draft/1",
        "authority": "draft-only",
        "approval_required": True,
        "repository": packet.repository,
        "submission": packet.submission_path,
        "submission_sha256": packet.submission_sha256,
        "program_sha256": packet.program_sha256,
        "pull_number": packet.pull_number,
        "pull_head": packet.pull_head,
        "reviewer": task.reviewer,
        "agent": "",
        "recommendation": "needs-human-judgment",
        **dict.fromkeys(
            (
                "rationale",
                "scope_fidelity",
                "non_circularity",
                "assumptions_and_existence",
                "interfaces_and_dependencies",
                "usefulness",
                "remaining_gaps",
            ),
            "",
        ),
        "source_checks": [
            {"url": url, "status": "not-checked", "finding": ""}
            for url in dict.fromkeys(source.url for source in packet.submission.sources)
        ],
    }


def research_review_markdown(draft: ResearchReviewDraft) -> str:
    fields = (
        "scope_fidelity",
        "non_circularity",
        "assumptions_and_existence",
        "interfaces_and_dependencies",
        "usefulness",
        "remaining_gaps",
    )
    return "\n\n".join(
        [
            "# DRAFT — maintainer approval required",
            "This agent-assisted recommendation grants no review credit or scientific acceptance.",
            f"Artifact: `{draft.submission}`\nSHA-256: `{draft.submission_sha256}`\n"
            f"Contract SHA-256: `{draft.program_sha256}`\n"
            f"PR: {draft.pull_number or 'merged artifact'}; "
            f"head: {draft.pull_head or 'not applicable'}",
            f"Assigned reviewer: @{draft.reviewer}\nAgent/model: {draft.agent}",
            f"Recommendation: **{draft.recommendation}**\n\n{draft.rationale}",
            *(
                f"## {field.replace('_', ' ').capitalize()}\n\n{getattr(draft, field)}"
                for field in fields
            ),
            "## Source checks\n\n"
            + "\n".join(
                f"- {check.url} — {check.status}: {check.finding}" for check in draft.source_checks
            ),
        ]
    )


def preparation_snapshot(programs: dict, records: list[dict], publications: dict) -> list[dict]:
    result = []
    for program in programs.values():
        accepted = {r["submission"]["task"] for r in records if preparation_completed(r, program)}
        waiting = {
            r["submission"]["task"]
            for r in records
            if preparation_reviewed(r, program) and not preparation_completed(r, program)
        }
        tasks = []
        for task in program.ordered_tasks():
            published = publications.get("tasks", {}).get(f"{program.id}:{task.id}", {})
            status = published.get("status", "unpublished")
            if task.id in accepted:
                status = "reviewed"
            elif task.id in waiting:
                status = "awaiting-author"
            elif status in {"accepted", "reviewed", "lean-checked"}:
                status = "unverified"
            elif published and set(task.depends_on) - accepted:
                status = "blocked"
            tasks.append(
                {
                    **task.model_dump(mode="json"),
                    "status": status,
                    "issue": published.get("issue"),
                    "owner": published.get("owner")
                    if status in {"in-progress", "in-review"}
                    else None,
                    "brief_command": f"uv run third research brief {program.id}:{task.id}",
                    "contributions": [
                        r
                        for r in records
                        if r["submission"]["program"] == program.id
                        and r["submission"]["task"] == task.id
                    ],
                }
            )
        result.append({**program.model_dump(mode="json"), "tasks": tasks})
    return result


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
    research_programs: dict | None = None,
    research_records: list[dict] | None = None,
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
                if status in {"accepted", "reviewed"}:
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
    preparation = preparation_snapshot(
        research_programs or {}, research_records or [], publications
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
        "preparation": preparation,
        "research_counts": {
            "programs": len(preparation),
            "ready": sum(t["status"] == "ready" for p in preparation for t in p["tasks"]),
            "reviewed_contributions": sum(
                bool(r["review"] and r["review"]["decision"] == "accepted")
                for r in research_records or []
            ),
        },
        "backlog": content["backlog"],
        "activity": publications.get("activity", []),
        "live": build_activity_snapshot(
            {**projects, **(research_programs or {})},
            publications,
            repository=repository,
            revision=revision,
        ),
        "counts": {
            "projects": len(public_projects),
            "checked": sum(p["checked_count"] for p in public_projects),
            "ready": sum(p["ready_count"] for p in public_projects),
            "targets": sum(len(p["tasks"]) for p in public_projects),
        },
    }


def build_activity_snapshot(
    projects: dict[str, Project], publications: dict, *, repository: str, revision: str
) -> dict:
    """Coordination metadata only; this payload cannot certify a Lean proposition."""
    tasks = []
    known = {}
    for project in projects.values():
        for task in project.tasks:
            key = f"{project.id}:{task.id}"
            known[key] = task.title
            published = publications.get("tasks", {}).get(key)
            if not published:
                continue
            tasks.append(
                {
                    "key": key,
                    "project": project.id,
                    "project_title": project.title,
                    "id": task.id,
                    "title": task.title,
                    "track": "preparation" if isinstance(project, ResearchProgram) else "proof",
                    **{
                        field: published.get(field)
                        for field in (
                            "issue",
                            "status",
                            "owner",
                            "claimed_at",
                            "last_activity_at",
                            "accepted_pr",
                        )
                    },
                }
            )
    events = [
        {**event, "title": known[event["task"]]}
        for event in publications.get("events", [])
        if event["task"] in known
    ]
    events.extend(
        {
            "id": f"pr-{pull['pr']}",
            "kind": "proof-merged",
            "at": pull["merged_at"],
            "actor": pull["author"],
            "title": pull["title"],
            "pr": pull["pr"],
        }
        for pull in publications.get("activity", [])
    )
    updated_at = publications.get("updated_at")
    recent = []
    if updated_at:
        now = datetime.fromisoformat(updated_at.replace("Z", "+00:00"))
        recent = [
            event
            for event in events
            if timedelta(0)
            <= now - datetime.fromisoformat(event["at"].replace("Z", "+00:00"))
            < timedelta(days=1)
        ]
    return {
        "counts_24h": {
            "claim_requests": sum(event["kind"] == "claim-requested" for event in recent),
            "proof_prs_merged": sum(event["kind"] == "proof-merged" for event in recent),
        },
        "schema_version": "public-activity/1",
        "repository": repository,
        "revision": revision,
        "updated_at": publications.get("updated_at"),
        "tasks": tasks,
        "events": sorted(events, key=lambda e: e["at"], reverse=True)[:50],
    }
