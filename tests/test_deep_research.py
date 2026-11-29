import json

import pytest
import test_preparation
from test_coordination import NOW, FakeGitHub
from test_preparation import CONFIG, ROOT, artifact, check_preparation, review

from open_theoretical_physics.adapters.preparation_html import render_preparation
from open_theoretical_physics.adapters.public_site import site_content
from open_theoretical_physics.adapters.research_repository import load_research, research_records
from open_theoretical_physics.application import (
    build_site_snapshot,
    preparation_brief,
    preparation_snapshot,
)
from open_theoretical_physics.cli import main
from open_theoretical_physics.coordination import read_state
from open_theoretical_physics.coordinator import Coordinator
from open_theoretical_physics.domain import PreparationTask, ResearchSubmission

workspace = test_preparation.workspace
PROGRAMS = load_research(ROOT)
PROGRAM = PROGRAMS["spinning-wormhole"]
TASK = "instability-obstructions"
KEY = f"{PROGRAM.id}:{TASK}"


@pytest.fixture
def deep_workspace(workspace):
    (workspace / "research/preparation.json").write_text(
        (ROOT / "research/preparation.json").read_text()
    )
    return workspace


def report():
    return dict(
        search_log=["Test fixture: inspected the listed source; no real research performed."],
        findings=[
            dict(
                statement="No applicable stability theorem established in this fixture.",
                evidence_kind="negative-finding",
                source_urls=[PROGRAM.sources[0].url],
                applicability="Selected family only; applicability remains unresolved.",
                limitations="A fixture cannot establish the absence of a theorem.",
            )
        ],
        synthesis="A documented gap remains; the parent question is open.",
        recommendation="Propose a bounded follow-up on the missing assumptions.",
    )


def submission(root, **changes):
    return artifact(
        root, task=TASK, program_version=PROGRAM.version, research_report=report(), **changes
    )


def test_deep_task_requires_a_bounded_brief():
    task = next(t for t in PROGRAM.tasks if t.id == TASK).model_dump()
    assert task["kind"] == "deep-research"
    for key in ("question", "decision_to_inform", "search_scope", "stopping_rule"):
        malformed = task | {
            "research_brief": task["research_brief"] | {key: [] if key == "search_scope" else ""}
        }
        with pytest.raises(ValueError):
            PreparationTask.model_validate(malformed)
    with pytest.raises(ValueError, match="bounded research brief"):
        PreparationTask.model_validate(task | {"research_brief": None})
    with pytest.raises(ValueError, match="bounded research brief"):
        PreparationTask.model_validate(task | {"kind": "investigation"})


@pytest.mark.parametrize(
    "mutation",
    ["missing", "no-method", "no-findings", "no-decision", "unknown-source", "proof-status"],
)
def test_submission_gate_rejects_incomplete_or_misleading_reports(deep_workspace, mutation):
    data = report()
    if mutation == "no-method":
        data["search_log"] = []
    elif mutation == "no-findings":
        data["findings"] = []
    elif mutation == "no-decision":
        data["recommendation"] = ""
    elif mutation == "unknown-source":
        data["findings"][0]["source_urls"] = ["https://example.com/unlisted"]
    elif mutation == "proof-status":
        data["findings"][0]["evidence_kind"] = "lean-checked"
    if mutation in {"missing", "unknown-source"}:
        _, path = artifact(
            deep_workspace,
            task=TASK,
            program_version=PROGRAM.version,
            research_report=None if mutation == "missing" else data,
        )
        with pytest.raises(ValueError):
            check_preparation(
                deep_workspace,
                deep_workspace,
                [
                    ("A", str(path.relative_to(deep_workspace))),
                    ("A", "attempts/28-alice-1/result.md"),
                ],
                "alice",
                "Refs #28",
            )
    else:
        with pytest.raises(ValueError):
            ResearchSubmission.model_validate(
                dict(artifact(deep_workspace)[0].model_dump(), research_report=data)
            )


def test_inconclusive_research_receives_review_credit_but_not_proof(deep_workspace):
    item, path = submission(deep_workspace)
    check_preparation(
        deep_workspace,
        deep_workspace,
        [("A", item.path), ("A", "attempts/28-alice-1/result.md")],
        "alice",
        "Refs #28",
    )
    review(deep_workspace, item, path)
    records = research_records(deep_workspace, PROGRAMS, CONFIG.repository)
    public = build_site_snapshot(
        {},
        None,
        {},
        site_content(ROOT),
        toolchain="test",
        generated_at=NOW.isoformat(),
        revision="a" * 40,
        repository=CONFIG.repository,
        research_programs=PROGRAMS,
        research_records=records,
    )
    assert public["research_counts"]["reviewed_contributions"] == 1
    assert public["counts"]["checked"] == 0
    assert public["preparation"][0]["scientific_status"] == "open"
    assert (
        next(t for t in public["preparation"][0]["tasks"] if t["id"] == TASK)["status"]
        == "reviewed"
    )


def test_deep_research_review_is_required_before_decomposition(deep_workspace):
    gh = FakeGitHub()
    gh.issue_list = [
        dict(
            number=i,
            user={"login": "owner"},
            labels=[],
            state="open",
            body=f"<!-- otp-task:{PROGRAM.id}:{t.id} -->",
        )
        for i, t in enumerate(PROGRAM.tasks, 27)
    ]
    form, path = artifact(deep_workspace, program_version=PROGRAM.version)
    review(deep_workspace, form, path)

    def state():
        records = research_records(deep_workspace, PROGRAMS, CONFIG.repository)
        Coordinator(gh, CONFIG, {}, ROOT, "base", PROGRAMS, records).cycle(
            NOW, apply=True, merge=True
        )
        return read_state(f"{PROGRAM.id}:stability-decomposition", gh.comments(29), CONFIG)[1]

    assert state().status == "blocked"
    item, path = submission(deep_workspace)
    # Merely submitting a report does not unlock the child.
    assert state().status == "blocked"
    review(deep_workspace, item, path)
    # Keep both exact review records; a reviewer must actually accept each artifact.
    (deep_workspace / "research/reviews/test.json").rename(
        deep_workspace / "research/reviews/deep.json"
    )
    form_path = deep_workspace / form.path
    review(deep_workspace, form, form_path)
    assert state().status == "ready"
    assert not any(event[0] == "merge" for event in gh.events)


def test_old_investigation_contract_and_credit_are_preserved(deep_workspace):
    old = test_preparation.PROGRAM
    assert old.version < PROGRAM.version
    item, path = artifact(deep_workspace, task=TASK)
    review(deep_workspace, item, path)
    records = research_records(deep_workspace, PROGRAMS, CONFIG.repository)
    assert records[0]["review"]["decision"] == "accepted"
    assert (
        next(t for t in preparation_snapshot(PROGRAMS, records, {})[0]["tasks"] if t["id"] == TASK)[
            "status"
        ]
        == "unpublished"
    )
    assert next(t for t in old.tasks if t.id == TASK).kind == "investigation"


def test_brief_template_and_readable_page_expose_deep_research_without_lean(monkeypatch, capsys):
    monkeypatch.setenv("PATH", "")
    assert main(["--root", str(ROOT), "research", "template", KEY, "--author", "alice"]) == 0
    template = json.loads(capsys.readouterr().out)
    assert template["program_version"] == PROGRAM.version
    assert set(template["research_report"]) == {
        "search_log",
        "findings",
        "synthesis",
        "recommendation",
    }
    with pytest.raises(ValueError):
        ResearchSubmission.model_validate(template)
    brief = preparation_brief(PROGRAM, TASK)
    assert "Stopping rule:" in brief and "Decision to inform:" in brief
    assert "no proof is required" in brief
    html = render_preparation(
        dict(
            repository=CONFIG.repository,
            revision="a" * 40,
            preparation=preparation_snapshot(PROGRAMS, [], {}),
        )
    )
    assert "Deep research brief" in html and "Stopping rule:" in html
    assert "Research needed first?" in html
