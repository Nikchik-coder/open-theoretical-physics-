import hashlib
import json
import runpy
import shutil
from datetime import timedelta

import pytest
from test_coordination import NOW, FakeGitHub, comment
from test_public_site import ROOT, report_for, snapshot

from open_theoretical_physics.adapters.preparation_html import render_preparation
from open_theoretical_physics.adapters.research_repository import (
    research_records,
    validate_submission,
)
from open_theoretical_physics.application import preparation_brief, preparation_snapshot
from open_theoretical_physics.catalog import load_catalog
from open_theoretical_physics.cli import main
from open_theoretical_physics.coordination import (
    CoordinatorConfig,
    TaskState,
    read_state,
    state_body,
)
from open_theoretical_physics.coordinator import Coordinator
from open_theoretical_physics.domain import ResearchProgram, ResearchSubmission

check_preparation = runpy.run_path(str(ROOT / "tools/check_submission.py"))["check_preparation"]

# Keep historical-contract regression fixtures stable as the live catalog evolves.
PROGRAM = ResearchProgram.model_validate_json(
    (ROOT / "research/programs/spinning-wormhole-v1.json").read_text()
)
PROGRAMS = {PROGRAM.id: PROGRAM}
KEY = "spinning-wormhole:stability-contract"
CONFIG = CoordinatorConfig(
    repository="owner/repo", operator="owner", projects=(), research_programs=(PROGRAM.id,)
)


@pytest.fixture
def workspace(tmp_path):
    shutil.copytree(ROOT / "research/programs", tmp_path / "research/programs")
    shutil.copy(ROOT / "research/preparation.json", tmp_path / "research/preparation.json")
    (tmp_path / "research/preparation.json").write_text(
        json.dumps(
            {
                "schema_version": "research-preparation/1",
                "programs": ["research/programs/spinning-wormhole-v1.json"],
            }
        )
    )
    (tmp_path / ".third").mkdir()
    (tmp_path / ".third/coordinator.json").write_text(CONFIG.model_dump_json())
    return tmp_path


def artifact(root, **changes):
    data = dict(
        schema_version="research-submission/1",
        program=PROGRAM.id,
        program_version=1,
        task="stability-contract",
        author="alice",
        attempt=1,
        agent="Test fixture; no real review",
        summary="A candidate mode-stability contract",
        artifact="Specify admissible modes.",
        assumptions=["Selected family only"],
        scope_changes="None proposed.",
        sources=[PROGRAM.sources[0].model_dump()],
        steps=[],
        unresolved=["Background existence"],
        alternatives=["Search for a growing mode"],
        supersedes=[],
    )
    data.update(changes)
    submission = ResearchSubmission.model_validate(data)
    path = root / submission.path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(submission.model_dump_json())
    return submission, path


def review(root, submission, path, **changes):
    data = dict(
        schema_version="research-review/1",
        submission=submission.path,
        submission_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        reviewer="Nikchik-coder",
        decision="accepted",
        reference="https://github.com/owner/repo/issues/1#issuecomment-123",
        rationale="Test fixture only",
        scope_fidelity="Matches the selected family",
        non_circularity="No circular premise",
        assumptions_and_existence="Existence remains open",
        interfaces_and_dependencies="Time convention explicit",
        usefulness="Defines the next task",
        remaining_gaps="No stability proof",
    )
    data.update(changes)
    target = root / "research/reviews/test.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data))


def test_cli_preparation_needs_no_lean(monkeypatch, capsys):
    monkeypatch.setenv("PATH", "")
    assert main(["--root", str(ROOT), "research", "validate"]) == 0
    assert main(["--root", str(ROOT), "research", "brief", KEY]) == 0
    assert "Scientific" not in capsys.readouterr().err
    assert "Scientific status stays open" in preparation_brief(PROGRAM, "stability-contract")


@pytest.mark.parametrize("mutation", ["cycle", "unknown", "duplicate", "solved"])
def test_program_rejects_invalid_dependencies_and_claimed_solution(mutation):
    data = PROGRAM.model_dump()
    if mutation == "cycle":
        data["tasks"][0]["depends_on"] = ("stability-decomposition",)
    elif mutation == "unknown":
        data["tasks"][0]["depends_on"] = ("nonexistent",)
    elif mutation == "duplicate":
        data["tasks"] = (*data["tasks"], data["tasks"][0])
    else:
        data["scientific_status"] = "proved"
    with pytest.raises(ValueError):
        ResearchProgram.model_validate(data)


@pytest.mark.parametrize(
    "mutation", ["hash", "self", "outsider", "foreign-reference", "missing-field"]
)
def test_reviews_require_binding_identity_and_substantive_fields(workspace, mutation):
    submission, path = artifact(workspace)
    changes = {
        "hash": {"submission_sha256": "0" * 64},
        "self": {"reviewer": "alice"},
        "outsider": {"reviewer": "mallory"},
        "foreign-reference": {"reference": "https://example.com/review"},
        "missing-field": {"non_circularity": ""},
    }[mutation]
    review(workspace, submission, path, **changes)
    with pytest.raises(ValueError):
        research_records(workspace, PROGRAMS, CONFIG.repository)


def test_research_credit_does_not_verify_parent_or_satisfy_formal_tasks(workspace):
    submission, path = artifact(workspace)
    review(workspace, submission, path)
    records = research_records(workspace, PROGRAMS, CONFIG.repository)
    public = preparation_snapshot(PROGRAMS, records, {})
    assert public[0]["scientific_status"] == "open"
    assert public[0]["tasks"][0]["status"] == "reviewed"
    formal = load_catalog(ROOT)
    forged = {"tasks": {"harmonic-oscillator:energy-conservation": {"status": "reviewed"}}}
    result = snapshot(formal, report_for(formal, set()), forged)
    assert result["counts"]["checked"] == 0
    assert result["projects"][0]["goal_status"] == "open"


def test_new_contract_preserves_old_credit_but_requires_new_review(workspace):
    submission, path = artifact(workspace)
    review(workspace, submission, path)
    newer = PROGRAM.model_copy(update={"version": 2})
    records = research_records(workspace, {PROGRAM.id: newer}, CONFIG.repository)
    result = preparation_snapshot({PROGRAM.id: newer}, records, {})
    assert result[0]["tasks"][0]["status"] == "unpublished"
    assert result[0]["tasks"][0]["contributions"][0]["review"]["decision"] == "accepted"
    with pytest.raises(ValueError, match="current program"):
        validate_submission(submission, {PROGRAM.id: newer})


def test_proposed_reduction_needs_steps_and_acyclic_dependencies(workspace):
    submission, _ = artifact(workspace, task="stability-decomposition")
    with pytest.raises(ValueError, match="explicit proposed steps"):
        validate_submission(submission, PROGRAMS)
    step = dict(
        id="one",
        statement="A",
        assumptions=[],
        depends_on=["one"],
        why_useful="Sufficient estimate",
        remaining_difficulty="Establish estimate",
    )
    with pytest.raises(ValueError, match="acyclic"):
        artifact(workspace, steps=[step])


def test_submission_gate_rejects_protected_changes_and_forged_attribution(workspace):
    submission, _ = artifact(workspace)
    changes = [("A", submission.path), ("A", "attempts/26-alice-1/result.md")]
    check_preparation(workspace, workspace, changes, "alice", "Refs #26")
    with pytest.raises(ValueError, match="author"):
        check_preparation(workspace, workspace, changes, "mallory", "Refs #26")
    for name in ("research/reviews/forged.json", "lean/lakefile.toml", "research/preparation.json"):
        with pytest.raises(ValueError, match="protected"):
            check_preparation(workspace, workspace, changes + [("A", name)], "alice", "Refs #26")
    with pytest.raises(ValueError, match="preserve"):
        check_preparation(workspace, workspace, [("M", submission.path)], "alice", "Refs #26")


def research_github():
    gh = FakeGitHub()
    gh.issue_list[0]["body"] = f"<!-- otp-task:{KEY} -->"
    return gh


def run_research(gh, now=NOW, records=None):
    return Coordinator(gh, CONFIG, {}, ROOT, "base", PROGRAMS, records).cycle(now, apply=True)


def test_research_claims_use_structured_milestones_and_absolute_limit():
    gh = research_github()
    gh.notes[20] = [comment(1, "alice", "/claim")]
    run_research(gh)
    assert read_state(KEY, gh.comments(20), CONFIG)[1].owner == "alice"
    gh.notes[20].append(comment(2, "alice", "Still working", hours=70))
    run_research(gh, NOW + timedelta(hours=73))
    assert read_state(KEY, gh.comments(20), CONFIG)[1].owner is None
    gh = research_github()
    gh.notes[20] = [comment(1, "alice", "/claim")]
    run_research(gh)
    update = (
        "/update\nDone: contract\nNext: review\nBlocked: none\n"
        "Files: artifact\nBudget used: unknown"
    )
    gh.notes[20].append(comment(2, "alice", update, hours=70))
    run_research(gh, NOW + timedelta(hours=73))
    assert read_state(KEY, gh.comments(20), CONFIG)[1].owner == "alice"
    gh.notes[20].append(comment(3, "alice", update, hours=335))
    run_research(gh, NOW + timedelta(hours=337))
    assert read_state(KEY, gh.comments(20), CONFIG)[1].owner is None


def test_forged_or_stale_review_state_cannot_complete_preparation():
    gh = research_github()
    gh.notes[20] = [comment(1, "owner", state_body(KEY, TaskState(status="reviewed"), "old"))]
    run_research(gh)
    assert read_state(KEY, gh.comments(20), CONFIG)[1].status == "ready"


def test_reviewed_artifacts_unlock_only_their_preparation_dependencies(workspace):
    gh = research_github()
    for number, task in enumerate(PROGRAM.tasks[1:], 21):
        gh.issue_list.append(
            dict(
                number=number,
                user={"login": "owner"},
                labels=[],
                state="open",
                body=f"<!-- otp-task:{PROGRAM.id}:{task.id} -->",
            )
        )
    records = []
    for task in PROGRAM.tasks[:2]:
        submission, path = artifact(workspace, task=task.id)
        review(workspace, submission, path)
        records += [
            r for r in research_records(workspace, PROGRAMS, CONFIG.repository) if r["review"]
        ]
    run_research(gh, records=records[:1])
    child = f"{PROGRAM.id}:stability-decomposition"
    assert read_state(child, gh.comments(22), CONFIG)[1].status == "blocked"
    run_research(gh, records=records)
    assert read_state(child, gh.comments(22), CONFIG)[1].status == "ready"
    assert read_state(KEY, gh.comments(20), CONFIG)[1].status == "reviewed"
    assert not any(event[0] == "merge" for event in gh.events)


def test_research_pr_enters_review_but_can_never_auto_merge(workspace):
    submission, path = artifact(workspace)
    gh = research_github()
    gh.notes[20] = [comment(1, "alice", "/claim")]
    run_research(gh)
    gh.changed = [
        {"filename": submission.path, "status": "added"},
        {"filename": "attempts/20-alice-1/result.md", "status": "added"},
    ]
    gh.pull_list = [
        dict(
            number=30,
            user={"login": "alice"},
            head={"sha": "head"},
            base={"ref": "main"},
            draft=False,
            body="Refs #20",
        )
    ]
    gh.source = lambda sha, name: path.read_text()
    Coordinator(gh, CONFIG, {}, ROOT, "base", PROGRAMS).cycle(NOW, apply=True, merge=True)
    assert read_state(KEY, gh.comments(20), CONFIG)[1].status == "in-review"
    assert not any(event[0] == "merge" for event in gh.events)
    gh.changed.append({"filename": "research/reviews/forged.json", "status": "added"})
    run_research(gh)
    assert read_state(KEY, gh.comments(20), CONFIG)[1].status == "in-progress"


def test_preparation_page_preserves_open_status_and_escapes_artifacts(workspace):
    submission, path = artifact(workspace, summary="<script>bad</script>")
    review(workspace, submission, path)
    records = research_records(workspace, PROGRAMS, CONFIG.repository)
    data = dict(
        repository="owner/repo",
        revision="a" * 40,
        preparation=preparation_snapshot(PROGRAMS, records, {}),
    )
    rendered = render_preparation(data)
    assert "Scientific question open" in rendered
    assert "<script>" not in rendered
    assert "alice" in rendered and "stability-decomposition" in rendered


def test_offline_or_closed_issue_never_invents_research_review():
    public = preparation_snapshot(
        PROGRAMS, [], {"tasks": {KEY: {"status": "reviewed", "issue": 26}}}
    )
    assert public[0]["tasks"][0]["status"] == "unverified"
    assert public[0]["scientific_status"] == "open"
    offline = preparation_snapshot(PROGRAMS, [], {})
    assert all(t["status"] == "unpublished" for t in offline[0]["tasks"])
