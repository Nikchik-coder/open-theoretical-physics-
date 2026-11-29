import copy
from argparse import Namespace

import pytest
from test_coordination import KEY, NOW, PROJECTS, FakeGitHub, comment, proof

from open_theoretical_physics.adapters.actions import require_actions_context
from open_theoretical_physics.adapters.github import GitHub
from open_theoretical_physics.coordination import (
    CoordinatorConfig,
    TaskState,
    read_state,
    state_body,
    writable_state_comment,
)
from open_theoretical_physics.coordinator import Coordinator
from open_theoretical_physics.local_coordination import run_coordination

CONFIG = CoordinatorConfig(
    repository="owner/repo",
    operator="owner",
    runtime="github-actions",
    projects=("entropy-graphs",),
)
BOT = {"login": "github-actions[bot]", "id": 41898282, "type": "Bot"}
CONTEXT = {
    "GITHUB_ACTIONS": "true",
    "GITHUB_REPOSITORY": "owner/repo",
    "GITHUB_REF": "refs/heads/main",
    "GITHUB_WORKFLOW_REF": "owner/repo/.github/workflows/coordinator.yml@refs/heads/main",
    "GITHUB_EVENT_NAME": "workflow_dispatch",
    "GITHUB_RUN_ID": "123",
}


class BotGitHub(FakeGitHub):
    def comment(self, issue, body, comment_id=None):
        if comment_id is not None:
            note = next(c for c in self.notes[issue] if c["id"] == comment_id)
            assert note["user"] == BOT, "the bot cannot edit a maintainer's comment"
        note = super().comment(issue, body, comment_id)
        note["user"] = BOT.copy()
        return note


def cycle(github, root, *, merge=False):
    return Coordinator(github, CONFIG, PROJECTS, root, "base").cycle(NOW, apply=True, merge=merge)


def test_migration_preserves_owner_claim_and_processed_commands(tmp_path):
    gh = BotGitHub()
    old = TaskState(owner="alice", claimed_at=NOW.isoformat(), handled=(1,))
    gh.notes[20] = [
        comment(1, "alice", "/claim"),
        comment(2, "owner", state_body(KEY, old, "legacy laptop record")),
        comment(3, "bob", "/claim"),
    ]
    legacy = copy.deepcopy(gh.notes[20][1])
    cycle(gh, tmp_path)
    identifier, current = read_state(KEY, gh.comments(20), CONFIG)
    assert current.owner == "alice" and current.handled == (1, 3)
    assert gh.notes[20][1] == legacy
    assert next(c for c in gh.notes[20] if c["id"] == identifier)["user"] == BOT
    count = len(gh.notes[20])
    cycle(gh, tmp_path)
    assert len(gh.notes[20]) == count
    assert read_state(KEY, gh.comments(20), CONFIG)[1] == current


@pytest.mark.parametrize("mutation", ["login", "id", "type", "disabled"])
def test_bot_identity_requires_canonical_login_id_type_and_enabled_runtime(mutation):
    note = comment(1, BOT["login"], state_body(KEY, TaskState(status="accepted"), "forged"))
    note["user"] = BOT.copy()
    config = CONFIG
    if mutation == "disabled":
        config = CONFIG.model_copy(update={"runtime": "laptop"})
    else:
        note["user"][mutation] = "impostor"
    assert read_state(KEY, [note], config) == (None, TaskState())


def test_latest_trusted_state_wins_over_legacy_and_forged_records():
    legacy = comment(1, "owner", state_body(KEY, TaskState(owner="old"), "old"))
    bot = comment(2, BOT["login"], state_body(KEY, TaskState(owner="alice"), "new"))
    bot["user"] = BOT.copy()
    forged = comment(3, "mallory", state_body(KEY, TaskState(status="accepted"), "fake"))
    assert read_state(KEY, [legacy, forged, bot], CONFIG)[1].owner == "alice"
    assert writable_state_comment(1, [legacy, bot], CONFIG.writer) is None
    assert writable_state_comment(2, [legacy, bot], CONFIG.writer) == 2


def test_bot_processes_competing_claims_once(tmp_path):
    gh = BotGitHub()
    gh.notes[20] = [comment(1, "alice", "/claim"), comment(2, "bob", "/claim")]
    cycle(gh, tmp_path)
    cycle(gh, tmp_path)
    actual = read_state(KEY, gh.comments(20), CONFIG)[1]
    assert actual.owner == "alice" and actual.handled == (1, 2)


def test_bot_recovers_merge_intent_without_editing_legacy_comment(tmp_path):
    gh = BotGitHub()
    gh.notes[20] = [
        comment(
            1,
            "owner",
            state_body(
                KEY, TaskState(status="in-review", accepted_pr=30, accepted_head="head"), "merging"
            ),
        )
    ]
    gh.pull = lambda number: {
        "merged_at": NOW.isoformat(),
        "head": {"sha": "head"},
        "base": {"ref": "main", "repo": {"full_name": "owner/repo"}},
    }
    cycle(gh, tmp_path)
    assert read_state(KEY, gh.comments(20), CONFIG)[1].status == "accepted"
    assert len(gh.notes[20]) == 2


@pytest.mark.parametrize("field", list(CONTEXT))
def test_writes_reject_forks_other_workflows_refs_events_and_local_sessions(field):
    context = {**CONTEXT, field: "untrusted"}
    with pytest.raises(ValueError):
        require_actions_context(CONFIG, context)


def test_expected_main_workflow_context_is_accepted():
    require_actions_context(CONFIG, CONTEXT)


def test_follow_up_dispatch_is_limited_to_known_workflows(monkeypatch):
    gh = GitHub("owner/repo")
    requests = []
    monkeypatch.setattr(gh, "api", lambda *args: requests.append(args))
    gh.dispatch("ci.yml")
    assert requests == [
        ("repos/owner/repo/actions/workflows/ci.yml/dispatches", "POST", {"ref": "main"})
    ]
    with pytest.raises(ValueError):
        gh.dispatch("untrusted.yml")


def test_actions_cycle_uses_job_token_and_dispatches_after_verified_merge(tmp_path, monkeypatch):
    gh = BotGitHub()
    proof(gh)
    gh.dispatch = lambda workflow: gh.events.append(("dispatch", workflow))
    gh.actor = lambda: pytest.fail("job tokens must not call the user identity endpoint")
    (tmp_path / ".third").mkdir()
    (tmp_path / ".third/coordinator.json").write_text(CONFIG.model_dump_json())
    for key, value in CONTEXT.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setattr("open_theoretical_physics.local_coordination.GitHub", lambda repo: gh)
    monkeypatch.setattr(
        "open_theoretical_physics.local_coordination.load_catalog", lambda root: PROJECTS
    )
    monkeypatch.setattr(
        "open_theoretical_physics.local_coordination.trusted_head", lambda root, gateway: "base"
    )
    run_coordination(
        Namespace(root=tmp_path, command="coordinate", apply=True, merge=True, watch=False)
    )
    assert ("merge", 30, "head") in gh.events
    assert gh.events[-2:] == [("dispatch", "ci.yml"), ("dispatch", "coordinator.yml")]


def test_bot_mode_blocks_laptop_writes_before_any_api_mutation(tmp_path, monkeypatch):
    (tmp_path / ".third").mkdir()
    (tmp_path / ".third/coordinator.json").write_text(CONFIG.model_dump_json())
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.setattr(
        "open_theoretical_physics.local_coordination.GitHub", lambda repo: BotGitHub()
    )
    with pytest.raises(ValueError, match="trusted coordinator workflow"):
        run_coordination(
            Namespace(root=tmp_path, command="coordinate", apply=True, merge=True, watch=False)
        )


@pytest.mark.parametrize("mutation", ["head", "repository", "missing-intent"])
def test_recovery_never_accepts_a_different_or_unidentified_merge(tmp_path, mutation):
    gh = BotGitHub()
    intent = TaskState(status="in-review", accepted_pr=30, accepted_head="head")
    merged = {
        "merged_at": NOW.isoformat(),
        "head": {"sha": "head"},
        "base": {"ref": "main", "repo": {"full_name": "owner/repo"}},
    }
    if mutation == "head":
        merged["head"]["sha"] = "changed-after-intent"
    elif mutation == "repository":
        merged["base"]["repo"]["full_name"] = "attacker/repo"
    else:
        intent = intent.model_copy(update={"accepted_head": None})
    gh.notes[20] = [comment(1, "owner", state_body(KEY, intent, "intent"))]
    gh.pull = lambda number: merged
    with pytest.raises(ValueError, match="merge recovery"):
        cycle(gh, tmp_path)
    assert read_state(KEY, gh.comments(20), CONFIG)[1].status == "in-review"
    assert not gh.events


def test_malformed_latest_trusted_record_fails_closed():
    old = comment(1, "owner", state_body(KEY, TaskState(), "old"))
    malformed = comment(2, BOT["login"], f'<!-- otp-state:{KEY} -->\n```json\n{{"status": 9}}\n```')
    malformed["user"] = BOT.copy()
    with pytest.raises(ValueError):
        read_state(KEY, [old, malformed], CONFIG)
