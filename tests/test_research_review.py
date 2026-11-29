import copy
import hashlib
import json
import shutil

import pytest
from test_preparation import CONFIG, PROGRAM, PROGRAMS, ROOT, artifact, review

from open_theoretical_physics.adapters.github_review import pull_review_packet, pull_review_queue
from open_theoretical_physics.adapters.research_repository import (
    local_review_packet,
    local_review_queue,
    review_contract_hashes,
)
from open_theoretical_physics.application import research_review_template
from open_theoretical_physics.cli import main
from open_theoretical_physics.domain import (
    ResearchReview,
    ResearchReviewDraft,
    validate_review_draft,
)


@pytest.fixture
def workspace(tmp_path):
    shutil.copytree(ROOT / "research/programs", tmp_path / "research/programs")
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


def complete_draft(packet):
    data = research_review_template(packet)
    for name in (
        "rationale",
        "scope_fidelity",
        "non_circularity",
        "assumptions_and_existence",
        "interfaces_and_dependencies",
        "usefulness",
        "remaining_gaps",
    ):
        data[name] = "Test fixture assessment, not a real review."
    data["agent"] = "Test fixture; model unknown"
    data["source_checks"][0]["finding"] = "Not checked in this synthetic test."
    return ResearchReviewDraft.model_validate(data)


class ReadOnlyGitHub:
    def __init__(self, root):
        submission, path = artifact(root)
        self.submission = submission
        self.pull_data = {
            "number": 50,
            "state": "open",
            "draft": False,
            "base": {"ref": "main", "sha": "b" * 40},
            "head": {"sha": "a" * 40},
            "user": {"login": "alice"},
            "changed_files": 2,
            "body": "Refs #27",
        }
        self.changes = [
            {"filename": submission.path, "status": "added"},
            {"filename": "attempts/27-alice-1/result.md", "status": "added"},
        ]
        self.sources = {
            ("a" * 40, submission.path): path.read_text(),
            ("a" * 40, "attempts/27-alice-1/result.md"): "Untrusted attempt data.",
            ("b" * 40, "research/preparation.json"): (
                root / "research/preparation.json"
            ).read_text(),
            ("b" * 40, "research/programs/spinning-wormhole-v1.json"): (
                root / "research/programs/spinning-wormhole-v1.json"
            ).read_text(),
        }
        self.reads = []
        self.calls = 0
        self.race = False

    def pulls(self):
        return [copy.deepcopy(self.pull_data)]

    def pull(self, number):
        assert number == 50
        self.calls += 1
        data = copy.deepcopy(self.pull_data)
        if self.race and self.calls % 2 == 0:
            data["head"]["sha"] = "c" * 40
        return data

    def files(self, number):
        assert number == 50
        return copy.deepcopy(self.changes)

    def source(self, sha, path):
        self.reads.append((sha, path))
        return self.sources[(sha, path)]


def test_local_queue_and_template_grant_no_credit(workspace):
    submission, path = artifact(workspace)
    packet = local_review_packet(workspace, "owner/repo", submission.path)
    assert packet.submission_sha256 == hashlib.sha256(path.read_bytes()).hexdigest()
    assert local_review_queue(workspace, "owner/repo")[0]["status"] == "needs-review"
    with pytest.raises(ValueError):
        ResearchReviewDraft.model_validate(research_review_template(packet))
    draft = complete_draft(packet)
    validate_review_draft(draft, packet)
    with pytest.raises(ValueError):
        ResearchReview.model_validate(draft.model_dump())
    assert local_review_queue(workspace, "owner/repo")
    review(workspace, submission, path)
    assert local_review_queue(workspace, "owner/repo") == []


@pytest.mark.parametrize(
    "field,value",
    [
        ("submission_sha256", "0" * 64),
        ("program_sha256", "0" * 64),
        ("reviewer", "alice"),
        ("repository", "other/repo"),
        ("pull_number", 51),
        ("pull_head", "d" * 40),
    ],
)
def test_draft_rejects_mismatched_bindings(workspace, field, value):
    submission, _ = artifact(workspace)
    packet = local_review_packet(workspace, "owner/repo", submission.path)
    draft = complete_draft(packet).model_copy(update={field: value})
    with pytest.raises(ValueError, match="stale"):
        validate_review_draft(draft, packet)


def test_agent_cannot_change_draft_authority_or_claim_human_approval(workspace):
    submission, _ = artifact(workspace)
    draft = complete_draft(local_review_packet(workspace, "owner/repo", submission.path))
    for field, value in [
        ("authority", "accept"),
        ("approval_required", False),
        ("decision", "accepted"),
    ]:
        with pytest.raises(ValueError):
            ResearchReviewDraft.model_validate({**draft.model_dump(), field: value})


def test_missing_and_duplicate_source_checks_are_rejected(workspace):
    submission, _ = artifact(workspace)
    packet = local_review_packet(workspace, "owner/repo", submission.path)
    draft = complete_draft(packet)
    extra = draft.source_checks[0].model_copy(update={"url": "https://example.org/unrelated"})
    with pytest.raises(ValueError, match="every submission source"):
        validate_review_draft(draft.model_copy(update={"source_checks": (extra,)}), packet)
    with pytest.raises(ValueError, match="duplicate"):
        validate_review_draft(
            draft.model_copy(update={"source_checks": draft.source_checks * 2}), packet
        )


def test_self_review_and_obsolete_contract_are_blocked(workspace):
    submission, _ = artifact(workspace, author=PROGRAM.tasks[0].reviewer)
    with pytest.raises(ValueError, match="self-review"):
        local_review_packet(workspace, "owner/repo", submission.path)
    submission, _ = artifact(workspace)
    current = workspace / "research/preparation.json"
    current.write_text(current.read_text().replace("v1.json", "v2.json"))
    assert local_review_queue(workspace, "owner/repo")[0]["status"] == "historical-contract"
    with pytest.raises(ValueError, match="current program"):
        local_review_packet(workspace, "owner/repo", submission.path)


def test_pr_packet_uses_only_bound_data_and_detects_head_race(workspace):
    github = ReadOnlyGitHub(workspace)
    hashes = review_contract_hashes(workspace, PROGRAMS)
    packet = pull_review_packet(github, "owner/repo", PROGRAMS, hashes, 50)
    assert packet.pull_head == "a" * 40
    assert packet.attempt_record == "Untrusted attempt data."
    assert {sha for sha, _ in github.reads} == {"a" * 40, "b" * 40}
    validate_review_draft(complete_draft(packet), packet)
    github.race = True
    with pytest.raises(ValueError, match="changed while"):
        pull_review_packet(github, "owner/repo", PROGRAMS, hashes, 50)


@pytest.mark.parametrize(
    "mutation",
    ["protected", "modified", "author", "truncated", "closed", "base", "contract", "catalog"],
)
def test_invalid_or_stale_pr_sources_are_blocked(workspace, mutation):
    github = ReadOnlyGitHub(workspace)
    if mutation == "protected":
        github.changes[1]["filename"] = "tools/run.py"
    elif mutation == "modified":
        github.changes[0]["status"] = "modified"
    elif mutation == "author":
        github.pull_data["user"]["login"] = "mallory"
    elif mutation == "truncated":
        github.pull_data["changed_files"] = 3
    elif mutation == "closed":
        github.pull_data["state"] = "closed"
    elif mutation == "base":
        github.pull_data["base"]["ref"] = "other"
    elif mutation == "contract":
        github.sources[("b" * 40, "research/programs/spinning-wormhole-v1.json")] += "\n"
    else:
        github.sources[("b" * 40, "research/preparation.json")] = '{"programs": []}'
    with pytest.raises(ValueError):
        pull_review_packet(
            github, "owner/repo", PROGRAMS, review_contract_hashes(workspace, PROGRAMS), 50
        )


def test_bounded_queue_marks_candidates_as_unvalidated(workspace):
    github = ReadOnlyGitHub(workspace)
    github.pulls = lambda: [github.pull_data, github.pull_data]
    queue = pull_review_queue(github, 1)
    assert queue["unscanned_pulls"] == 1
    assert "not yet validated" in queue["candidates"][0]["status"]
    assert github.reads == []
    with pytest.raises(ValueError):
        pull_review_queue(github, 26)


def test_cli_handoff_checks_current_content_and_never_writes_review(workspace, capsys):
    submission, path = artifact(workspace)
    args = ["--root", str(workspace), "research"]
    assert main([*args, "review-brief", submission.path]) == 0
    session = json.loads(capsys.readouterr().out)
    assert session["packet"]["authority"] == "draft-only"
    packet = local_review_packet(workspace, "owner/repo", submission.path)
    draft = complete_draft(packet)
    relative = ".third/local/research-reviews/test.json"
    destination = workspace / relative
    destination.parent.mkdir(parents=True)
    destination.write_text(draft.model_dump_json())
    assert main([*args, "review-check", relative, "--markdown"]) == 0
    assert "DRAFT — maintainer approval required" in capsys.readouterr().out
    assert not (workspace / "research/reviews").exists()
    path.write_text(path.read_text() + "\n")
    assert main([*args, "review-check", relative]) == 1
    assert "stale" in capsys.readouterr().err
    assert main([*args, "review-check", submission.path]) == 1


def test_cli_remote_queue_and_pr_brief(workspace, monkeypatch, capsys):
    github = ReadOnlyGitHub(workspace)
    monkeypatch.setattr("open_theoretical_physics.research_review_cli.GitHub", lambda _: github)
    args = ["--root", str(workspace), "research"]
    assert main([*args, "review-queue", "--github", "--limit", "1"]) == 0
    assert json.loads(capsys.readouterr().out)["github"]["candidates"][0]["pull"] == 50
    assert main([*args, "review-brief", "--pull", "50", "--template"]) == 0
    assert json.loads(capsys.readouterr().out)["pull_head"] == "a" * 40
