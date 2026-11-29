import copy

import pytest
from test_actions_coordinator import CONFIG, CONTEXT
from test_public_site import ROOT

from open_theoretical_physics.adapters.activity_feed import publish_activity
from open_theoretical_physics.adapters.github import GitHub
from open_theoretical_physics.adapters.public_site import PublicGitHubSnapshot
from open_theoretical_physics.application import build_activity_snapshot
from open_theoretical_physics.catalog import load_catalog
from open_theoretical_physics.coordination import TaskState, state_body


class FeedGitHub(GitHub):
    def __init__(self, refs=None):
        super().__init__(CONFIG.repository)
        self.calls = []
        self.refs = refs or []

    def api(self, path, method="GET", data=None):
        self.calls.append((path, method, data))
        return self.refs if method == "GET" else {"sha": "new"}


PAYLOAD = {
    "schema_version": "public-activity/1",
    "repository": CONFIG.repository,
    "updated_at": "2026-11-29T09:00:00+00:00",
    "tasks": [],
    "events": [],
}


def test_activity_initial_branch_is_isolated_and_contains_only_public_json():
    gh = FeedGitHub([{"ref": "refs/heads/site-state-other", "object": {"sha": "unrelated"}}])
    publish_activity(gh, CONFIG, PAYLOAD, CONTEXT)
    tree, commit, ref = [data for _, method, data in gh.calls if method == "POST"]
    assert list(tree) == ["tree"] and len(tree["tree"]) == 1
    assert tree["tree"][0]["path"] == "activity.json"
    assert commit["parents"] == []
    assert ref["ref"] == "refs/heads/site-state"
    assert not any("/heads/main" in path for path, _, _ in gh.calls)


def test_activity_updates_are_fast_forward_only():
    gh = FeedGitHub([{"ref": "refs/heads/site-state", "object": {"sha": "previous"}}])
    publish_activity(gh, CONFIG, PAYLOAD, CONTEXT)
    assert gh.calls[-2][2]["parents"] == ["previous"]
    assert gh.calls[-1][1:] == ("PATCH", {"sha": "new", "force": False})


@pytest.mark.parametrize("change", ["context", "repository", "schema", "oversized"])
def test_activity_rejects_unsafe_publication_before_any_network_calls(change):
    gh, payload, context = FeedGitHub(), copy.deepcopy(PAYLOAD), dict(CONTEXT)
    if change == "context":
        context["GITHUB_REF"] = "refs/pull/24/merge"
    elif change == "repository":
        payload["repository"] = "other/repo"
    elif change == "schema":
        payload["schema_version"] = "lean-check/1"
    else:
        payload["extra"] = "x" * 500_001
    with pytest.raises(ValueError):
        publish_activity(gh, CONFIG, payload, context)
    assert gh.calls == []


def test_public_activity_expires_claims_and_does_not_publish_raw_comments():
    key = "constant-acceleration:initial-conditions"

    class PublicGitHub:
        def issues(self):
            return [
                {
                    "number": 18,
                    "user": {"login": CONFIG.operator},
                    "body": f"<!-- otp-task:{key} -->",
                }
            ]

        def comments(self, issue):
            state = TaskState(
                status="in-review", owner="alice", claimed_at="2026-11-28T01:00:00Z", handled=(1, 2)
            )
            return [
                {
                    "id": 1,
                    "user": {"login": "alice"},
                    "body": "/claim\nDO NOT PUBLISH",
                    "created_at": "2026-11-28T01:00:00Z",
                },
                {
                    "id": 2,
                    "user": {"login": "bob"},
                    "body": "/claim",
                    "created_at": "2026-11-28T02:00:00Z",
                },
                {
                    "id": 3,
                    "user": {"login": CONFIG.operator},
                    "body": state_body(key, state, "confirmed"),
                    "created_at": "2026-11-28T02:01:00Z",
                },
                {
                    "id": 4,
                    "user": {"login": "mallory"},
                    "body": "/claim",
                    "created_at": "2026-11-29T08:59:00Z",
                },
            ]

    publications = PublicGitHubSnapshot(PublicGitHub(), CONFIG).read(
        updated_at=PAYLOAD["updated_at"], proof_prs=[]
    )
    assert publications["tasks"][key]["status"] == "expired"
    assert publications["tasks"][key]["owner"] is None
    result = build_activity_snapshot(
        load_catalog(ROOT), publications, repository=CONFIG.repository, revision="a" * 40
    )
    assert len(result["events"]) == 2
    assert all(event["kind"] == "claim-requested" for event in result["events"])
    assert "DO NOT PUBLISH" not in str(result) and "mallory" not in str(result)
    assert "checked" not in result and "goal_status" not in result
