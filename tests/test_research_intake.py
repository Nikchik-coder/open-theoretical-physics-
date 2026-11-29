import hashlib
import json

import pytest
import test_preparation
from test_coordination import NOW, FakeGitHub, comment
from test_preparation import CONFIG, PROGRAM, ROOT, artifact, check_preparation, review

from open_theoretical_physics.adapters.preparation_html import render_preparation
from open_theoretical_physics.adapters.public_site import site_content
from open_theoretical_physics.adapters.research_repository import research_records
from open_theoretical_physics.application import build_site_snapshot, preparation_snapshot
from open_theoretical_physics.cli import main
from open_theoretical_physics.coordination import read_state
from open_theoretical_physics.coordinator import Coordinator
from open_theoretical_physics.domain import ResearchProgram, preparation_completed
from open_theoretical_physics.local_coordination import publish

workspace = test_preparation.workspace
PLAN = "stability-decomposition"
CHILD = "stability-contract"
STEP = dict(
    id="one",
    statement="Specify a candidate criterion",
    assumptions=["Fixed scope"],
    depends_on=[],
    why_useful="Expose the missing implication",
    remaining_difficulty="Prove sufficiency",
)


def intake_program(root, route="assisted"):
    data = PROGRAM.model_dump()
    data["intake"] = dict(researcher="carol", source_issue=10, decomposition_route=route)
    plan = next(t for t in data["tasks"] if t["id"] == PLAN)
    child = next(t for t in data["tasks"] if t["id"] == CHILD)
    plan["depends_on"], child["depends_on"] = [], [PLAN]
    data["tasks"] = [plan, child]
    program = ResearchProgram.model_validate(data)
    (root / f"research/programs/{program.id}-v1.json").write_text(program.model_dump_json())
    return program


def approval(root, submission, path, **changes):
    data = dict(
        schema_version="research-approval/1",
        submission=submission.path,
        submission_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        researcher="carol",
        decision="approved",
        reference="https://github.com/owner/repo/issues/10#issuecomment-456",
        rationale="Test fixture only: this version addresses the intended question",
    )
    data.update(changes)
    target = root / "research/approvals/author.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(data))


def records(root, program):
    return research_records(root, {program.id: program}, CONFIG.repository)


def public(program, data):
    publications = {
        "tasks": {
            f"{program.id}:{task.id}": dict(issue=i, status="ready")
            for i, task in enumerate(program.tasks, 20)
        }
    }
    return preparation_snapshot({program.id: program}, data, publications)[0]


def test_assisted_plan_needs_agreement_but_review_credit_survives(workspace):
    program = intake_program(workspace)
    submission, path = artifact(workspace, task=PLAN, steps=[STEP])
    review(workspace, submission, path)
    data = records(workspace, program)
    assert [t["status"] for t in public(program, data)["tasks"]] == ["awaiting-author", "blocked"]
    snapshot = build_site_snapshot(
        {},
        None,
        {},
        site_content(ROOT),
        toolchain="test",
        generated_at=NOW.isoformat(),
        revision="a" * 40,
        repository=CONFIG.repository,
        research_programs={program.id: program},
        research_records=data,
    )
    assert snapshot["research_counts"]["reviewed_contributions"] == 1
    assert snapshot["counts"]["checked"] == 0
    assert snapshot["preparation"][0]["scientific_status"] == "open"
    approval(workspace, submission, path)
    data = records(workspace, program)
    assert [t["status"] for t in public(program, data)["tasks"]] == ["reviewed", "ready"]
    for decision in ("changes-requested", "withdrawn"):
        approval(workspace, submission, path, decision=decision)
        data = records(workspace, program)
        assert data[0]["review"]["decision"] == "accepted"
        assert not preparation_completed(data[0], program)


def test_author_own_plan_still_requires_independent_review(workspace):
    program = intake_program(workspace, "author-provided")
    submission, path = artifact(workspace, task=PLAN, steps=[STEP], author="carol")
    data = records(workspace, program)
    assert data[0]["author_approval_status"] == "author-provided"
    assert not preparation_completed(data[0], program)
    review(workspace, submission, path)
    assert preparation_completed(records(workspace, program)[0], program)
    approval(workspace, submission, path, decision="withdrawn")
    assert not preparation_completed(records(workspace, program)[0], program)


@pytest.mark.parametrize("mutation", ["hash", "identity", "foreign-reference", "non-plan"])
def test_approval_rejects_wrong_version_author_reference_or_task(workspace, mutation):
    program = intake_program(workspace)
    task = CHILD if mutation == "non-plan" else PLAN
    submission, path = artifact(workspace, task=task, steps=[STEP])
    changes = {
        "hash": {"submission_sha256": "0" * 64},
        "identity": {"researcher": "mallory"},
        "foreign-reference": {
            "reference": "https://github.com/elsewhere/repo/issues/1#issuecomment-2"
        },
        "non-plan": {},
    }[mutation]
    approval(workspace, submission, path, **changes)
    with pytest.raises(ValueError):
        records(workspace, program)


def test_new_attempt_does_not_inherit_author_agreement(workspace):
    program = intake_program(workspace)
    first, path = artifact(workspace, task=PLAN, steps=[STEP])
    approval(workspace, first, path)
    second, path = artifact(workspace, task=PLAN, steps=[STEP], attempt=2, supersedes=[first.path])
    review(workspace, second, path)
    data = records(workspace, program)
    assert not any(preparation_completed(r, program) for r in data)
    assert (
        next(r for r in data if r["submission"]["attempt"] == 2)["author_approval_status"]
        == "awaiting-author"
    )
    newer = program.model_copy(update={"version": 2})
    assert not any(preparation_completed(r, newer) for r in data)


def test_intake_requires_a_plan_and_independent_reviewer(workspace):
    data = intake_program(workspace).model_dump()
    data["intake"]["researcher"] = "Nikchik-coder"
    with pytest.raises(ValueError, match="independent"):
        ResearchProgram.model_validate(data)
    data["intake"]["researcher"] = "carol"
    data["tasks"] = [data["tasks"][1] | {"depends_on": []}]
    with pytest.raises(ValueError, match="decomposition milestone"):
        ResearchProgram.model_validate(data)


def test_coordinator_waits_for_author_and_reblocks_after_withdrawal(workspace):
    program = intake_program(workspace)
    submission, path = artifact(workspace, task=PLAN, steps=[STEP])
    review(workspace, submission, path)
    gh = FakeGitHub()
    gh.issue_list = [
        dict(
            number=i,
            user={"login": "owner"},
            labels=[],
            state="open",
            body=f"<!-- otp-task:{program.id}:{t.id} -->",
        )
        for i, t in enumerate(program.tasks, 20)
    ]
    gh.notes[20] = [comment(1, "alice", "/claim")]

    def cycle():
        Coordinator(
            gh, CONFIG, {}, ROOT, "base", {program.id: program}, records(workspace, program)
        ).cycle(NOW, apply=True)
        return [
            read_state(f"{program.id}:{t.id}", gh.comments(i), CONFIG)[1]
            for i, t in enumerate(program.tasks, 20)
        ]

    states = cycle()
    assert [s.status for s in states] == ["awaiting-author", "blocked"]
    assert states[0].owner is None
    approval(workspace, submission, path)
    assert [s.status for s in cycle()] == ["reviewed", "ready"]
    approval(workspace, submission, path, decision="withdrawn")
    assert [s.status for s in cycle()] == ["awaiting-author", "blocked"]


def test_publisher_cannot_bypass_author_agreement(workspace):
    intake_program(workspace)
    submission, path = artifact(workspace, task=PLAN, steps=[STEP])
    review(workspace, submission, path)
    (workspace / "research/catalog.json").write_text('{"projects": []}')
    gh = FakeGitHub()
    gh.issue_list = []
    gh.labels = lambda: None

    def create(title, body):
        result = dict(number=20 + len(gh.issue_list), html_url="https://example.com/task")
        gh.issue_list.append(result)
        return result

    gh.project_issue = create
    publish(workspace, gh, CONFIG, {}, True, research_only=True)
    assert [e[2] for e in gh.events if e[0] == "status"] == ["awaiting-author", "blocked"]


def test_contributor_cannot_include_their_own_approval_record(workspace):
    intake_program(workspace)
    submission, _ = artifact(workspace, task=PLAN, steps=[STEP])
    with pytest.raises(ValueError, match="protected"):
        check_preparation(
            workspace,
            workspace,
            [
                ("A", submission.path),
                ("A", "attempts/20-alice-1/result.md"),
                ("A", "research/approvals/forged.json"),
            ],
            "alice",
            "Refs #20",
        )


def test_approval_schema_needs_no_lean(monkeypatch, capsys):
    monkeypatch.setenv("PATH", "")
    assert main(["--root", str(ROOT), "research", "schema", "--record", "approval"]) == 0
    assert "submission_sha256" in json.loads(capsys.readouterr().out)["required"]


def test_readable_intake_page_keeps_author_agreement_separate(workspace):
    program = intake_program(workspace)
    submission, path = artifact(workspace, task=PLAN, steps=[STEP])
    review(workspace, submission, path)
    approval(workspace, submission, path)
    html = render_preparation(
        dict(
            repository=CONFIG.repository,
            revision="a" * 40,
            preparation=[public(program, records(workspace, program))],
        )
    )
    assert "Provide your own plan" in html and "Ask for help drafting it" in html
    assert "@carol" in html and "Original question" in html
    assert "Author agreement: approved" in html and "Author’s response" in html
    assert "Scientific question open" in html
