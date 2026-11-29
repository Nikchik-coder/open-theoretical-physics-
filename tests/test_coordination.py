import copy
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from open_theoretical_physics.adapters.lean import lint_source
from open_theoretical_physics.catalog import load_catalog, proof_path
from open_theoretical_physics.coordination import (
    CoordinatorConfig,
    TaskState,
    command,
    expired,
    read_state,
    state_body,
    submission_tasks,
)
from open_theoretical_physics.coordinator import Coordinator
from open_theoretical_physics.local_coordination import laptop_lock

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 11, 29, 9, tzinfo=UTC)
CONFIG = CoordinatorConfig(repository="owner/repo", operator="owner", projects=("entropy-graphs",))
PROJECTS = load_catalog(ROOT)
PROJECT = PROJECTS["entropy-graphs"]
KEY = "entropy-graphs:cut-nonnegative"


def comment(identifier, login, body, hours=0):
    return {
        "id": identifier,
        "user": {"login": login},
        "body": body,
        "created_at": (NOW + timedelta(hours=hours)).isoformat(),
    }


class FakeGitHub:
    def __init__(self):
        self.issue_list = [
            {
                "number": 20,
                "user": {"login": "owner"},
                "labels": [],
                "state": "open",
                "body": f"<!-- otp-task:{KEY} -->",
            }
        ]
        self.notes = {20: []}
        self.pull_list = []
        self.events = []
        self.main = "base"
        self.report = {}
        self.current_head = "head"
        self.changed = []

    def issues(self):
        return copy.deepcopy(self.issue_list)

    def comments(self, issue):
        return copy.deepcopy(self.notes[issue])

    def comment(self, issue, body, comment_id=None):
        if comment_id is None:
            note = comment(1000 + len(self.notes[issue]), "owner", body)
            self.notes[issue].append(note)
        else:
            note = next(c for c in self.notes[issue] if c["id"] == comment_id)
            note["body"] = body
        self.events.append(("comment", issue))
        return note

    def project_status(self, issue, status, owner):
        self.events.append(("status", issue["number"], status, owner))

    def pulls(self):
        return self.pull_list

    def files(self, number):
        return self.changed

    def source(self, sha, path):
        return "theorem exampleProof : True := True.intro"

    def proof_run(self, pull):
        return 42, self.report

    def head(self):
        return self.main

    def pull(self, number):
        return {"head": {"sha": self.current_head}, "mergeable_state": "clean", "body": "Refs #20"}

    def merge(self, number, sha):
        self.events.append(("merge", number, sha))


def run(github, apply=True, merge=False, now=NOW, root=None):
    # Candidate PRs can add the example proof to this checkout. The coordinator's
    # trusted base is a distinct snapshot, so isolate it in policy tests too.
    with TemporaryDirectory() as directory:
        return Coordinator(github, CONFIG, PROJECTS, root or Path(directory), "base").cycle(
            now,
            apply=apply,
            merge=merge,
        )


def state(github):
    return read_state(KEY, github.comments(20), CONFIG)[1]


def proof(github):
    task = PROJECT.tasks[0]
    github.changed = [
        {"filename": proof_path(task.proof_module), "status": "added"},
        {"filename": "attempts/20-alice-1/result.md", "status": "added"},
    ]
    github.pull_list = [
        {
            "number": 30,
            "user": {"login": "alice"},
            "head": {"sha": "head"},
            "base": {"ref": "main"},
            "draft": False,
            "body": "Refs #20",
        }
    ]
    github.report = {
        "schema_version": "catalog-check/1",
        "head_sha": "head",
        "base_sha": "base",
        "projects": [
            {
                "project": PROJECT.id,
                "tasks": [
                    {
                        "task": task.id,
                        "target": task.target,
                        "declaration": task.proof_declaration,
                        "status": "lean-checked",
                    }
                ],
            }
        ],
    }


def test_first_claim_wins_and_restart_is_idempotent():
    gh = FakeGitHub()
    gh.notes[20] = [comment(1, "alice", "/claim"), comment(2, "bob", "/claim")]
    run(gh)
    assert state(gh).owner == "alice"
    assert state(gh).handled == (1, 2)
    assert len(gh.notes[20]) == 3
    run(gh)
    assert state(gh).owner == "alice" and len(gh.notes[20]) == 3


def test_dry_run_has_no_remote_mutations():
    gh = FakeGitHub()
    gh.notes[20] = [comment(1, "alice", "/claim")]
    assert any("confirmed" in a for a in run(gh, apply=False))
    assert gh.events == []


def test_forged_state_is_ignored_and_only_owner_can_release():
    gh = FakeGitHub()
    gh.notes[20] = [
        comment(1, "mallory", state_body(KEY, TaskState(status="accepted"), "fake")),
        comment(2, "alice", "/claim"),
        comment(3, "bob", "/release other"),
    ]
    run(gh)
    assert state(gh).status == "in-progress" and state(gh).owner == "alice"
    gh.notes[20].append(comment(4, "alice", "/release missing_input"))
    run(gh)
    assert state(gh).owner is None and state(gh).status == "ready"


def test_expiry_survives_restart_without_replaying_old_claim():
    gh = FakeGitHub()
    gh.notes[20] = [comment(1, "alice", "/claim")]
    run(gh)
    run(gh, now=NOW + timedelta(hours=25))
    assert state(gh).owner is None and state(gh).status == "ready"
    run(gh, now=NOW + timedelta(hours=25))
    assert state(gh).owner is None


def test_heartbeat_extends_idle_limit_but_not_absolute_limit():
    claimed = TaskState(owner="alice", claimed_at=(NOW - timedelta(hours=30)).isoformat())
    notes = [comment(1, "alice", "working", hours=-1)]
    assert not expired(claimed, notes, NOW, CONFIG)
    assert expired(claimed, notes, NOW + timedelta(hours=43), CONFIG)


def test_blocked_dependencies_cannot_be_claimed():
    gh = FakeGitHub()
    gh.issue_list[0]["body"] = "<!-- otp-task:entropy-graphs:boundary-symmetry -->"
    gh.notes[20] = [comment(1, "alice", "/claim")]
    run(gh)
    actual = read_state("entropy-graphs:boundary-symmetry", gh.comments(20), CONFIG)[1]
    assert actual.status == "blocked" and actual.owner is None


def test_per_account_claim_limit_across_tasks():
    gh = FakeGitHub()
    issue = copy.deepcopy(gh.issue_list[0])
    issue.update(number=21, body="<!-- otp-task:entropy-graphs:cut-complement -->")
    gh.issue_list.append(issue)
    gh.notes[20] = [comment(1, "alice", "/claim")]
    gh.notes[21] = [comment(2, "alice", "/claim")]
    run(gh)
    assert state(gh).owner == "alice"
    assert read_state("entropy-graphs:cut-complement", gh.notes[21], CONFIG)[1].owner is None


@pytest.mark.parametrize("mutation", ["protected", "modified", "wrong-author", "wrong-issue"])
def test_automatic_submission_rejects_unrelated_changes(mutation):
    gh = FakeGitHub()
    proof(gh)
    if mutation == "protected":
        gh.changed.append({"filename": ".github/workflows/ci.yml", "status": "added"})
    elif mutation == "modified":
        gh.changed[0]["status"] = "modified"
    elif mutation == "wrong-author":
        gh.changed[1]["filename"] = "attempts/20-bob-1/result.md"
    else:
        gh.changed[1]["filename"] = "attempts/21-alice-1/result.md"
    with pytest.raises(ValueError):
        submission_tasks(gh.changed, PROJECTS, {KEY: 20}, "alice")


@pytest.mark.parametrize("mutation", ["head", "base", "target", "current-head", "main"])
def test_stale_or_wrong_reports_never_merge(mutation):
    gh = FakeGitHub()
    proof(gh)
    if mutation == "head":
        gh.report["head_sha"] = "old"
    elif mutation == "base":
        gh.report["base_sha"] = "old"
    elif mutation == "target":
        gh.report["projects"][0]["tasks"][0]["target"] = "Fake.Target"
    elif mutation == "current-head":
        gh.current_head = "new"
    else:
        gh.main = "new"
    actions = run(gh, merge=True)
    assert any("held" in action for action in actions)
    assert not any(e[0] == "merge" for e in gh.events)


def test_success_merges_exact_sha_and_preserves_pending_expert_review():
    gh = FakeGitHub()
    proof(gh)
    assert any("merged" in action for action in run(gh, merge=True))
    assert ("merge", 30, "head") in gh.events
    assert state(gh).status == "accepted" and state(gh).accepted_pr == 30
    assert PROJECT.expert_review == "pending"


def test_merge_requires_explicit_flag():
    gh = FakeGitHub()
    proof(gh)
    assert any("eligible" in a for a in run(gh))
    assert not any(e[0] == "merge" for e in gh.events)


@pytest.mark.parametrize("late", [False, True])
def test_proof_cannot_auto_close_unrelated_research_goals(late):
    gh = FakeGitHub()
    proof(gh)
    body = "Refs #20\nCloses #1"
    if late:
        gh.pull = lambda number: {"head": {"sha": "head"}, "mergeable_state": "clean", "body": body}
    else:
        gh.pull_list[0]["body"] = body
    assert any("closing keywords" in a for a in run(gh, merge=True))
    assert not any(e[0] == "merge" for e in gh.events)


def test_pending_proof_prevents_new_claims():
    gh = FakeGitHub()
    proof(gh)
    gh.notes[20] = [comment(1, "bob", "/claim")]
    run(gh)
    assert state(gh).status == "in-review" and state(gh).owner is None


def test_release_during_pending_proof_keeps_new_claims_paused():
    gh = FakeGitHub()
    gh.notes[20] = [comment(1, "alice", "/claim")]
    run(gh)
    proof(gh)
    gh.notes[20].extend([comment(2, "alice", "/release done"), comment(3, "bob", "/claim")])
    run(gh)
    assert state(gh).status == "in-review" and state(gh).owner is None


def test_existing_trusted_proof_cannot_be_replaced(tmp_path):
    gh = FakeGitHub()
    proof(gh)
    path = tmp_path / gh.changed[0]["filename"]
    path.parent.mkdir(parents=True)
    path.write_text("accepted proof")
    assert any("already exists" in a for a in run(gh, root=tmp_path, merge=True))
    assert not any(e[0] == "merge" for e in gh.events)


def test_recover_merge_after_interrupted_status_update():
    gh = FakeGitHub()
    gh.notes[20] = [
        comment(
            1,
            "owner",
            state_body(
                KEY,
                TaskState(status="in-review", accepted_pr=30, accepted_head="head"),
                "merging",
            ),
        )
    ]
    gh.pull = lambda number: {
        "merged_at": NOW.isoformat(),
        "head": {"sha": "head"},
        "base": {"ref": "main", "repo": {"full_name": "owner/repo"}},
    }
    run(gh)
    assert state(gh).status == "accepted"


def test_gh_pagination_works_with_installed_older_cli(monkeypatch):
    from open_theoretical_physics.adapters.github import GitHub

    gh = GitHub("owner/repo")
    monkeypatch.setattr(gh, "_request", lambda *a, **kw: b"[1, 2]\n[3]")
    assert gh.pages("endpoint") == [1, 2, 3]


@pytest.mark.parametrize(
    "source",
    [
        "import Lean",
        "run_elab x",
        'def s := "payload"',
        "set_option debug.skipKernelTC true",
        "builtin_initialize x",
    ],
)
def test_execution_constructs_are_rejected_before_lean(source):
    with pytest.raises(ValueError):
        lint_source(source)


def test_command_parser_ignores_quoted_or_embedded_commands():
    assert command("An example: /claim") is None
    assert command("> /claim") is None
    assert command("/release missing_input\nDetails") == ("release", "missing_input")


def test_single_laptop_lock_prevents_two_coordinators(tmp_path):
    with laptop_lock(tmp_path), pytest.raises(ValueError, match="another coordinator"):
        with laptop_lock(tmp_path):
            pytest.fail("second process obtained lock")
