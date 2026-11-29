import copy
import io
import json
import zipfile

import pytest

from open_theoretical_physics.adapters.github import GitHub


def transport(*, linked=False, report_number=30):
    pull = {
        "number": 30,
        "head": {"sha": "head", "ref": "task/20-proof", "repo": {"full_name": "alice/fork"}},
    }
    run = {
        "id": 42,
        "event": "pull_request",
        "path": ".github/workflows/ci.yml",
        "head_sha": "head",
        "head_branch": "task/20-proof",
        "head_repository": {"full_name": "alice/fork"},
        "repository": {"full_name": "owner/repo"},
        "pull_requests": [{"number": 30}] if linked else [],
        "status": "completed",
        "conclusion": "success",
    }
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as output:
        output.writestr("lean-check.json", json.dumps({"pull_request": report_number}))
    gh = GitHub("owner/repo")
    requests = []

    def api(path):
        requests.append(path)
        if "/actions/runs?" in path:
            return {"workflow_runs": [copy.deepcopy(run)]}
        assert path == "repos/owner/repo/actions/runs/42/artifacts"
        return {
            "artifacts": [{"id": 7, "name": "lean-check", "expired": False, "size_in_bytes": 100}]
        }

    gh.api = api
    gh._request = lambda path: archive.getvalue()
    return gh, pull, run, requests


@pytest.mark.parametrize("linked", [False, True])
def test_fork_ci_matches_exact_origin_and_report_even_without_pr_array(linked):
    gh, pull, _, _ = transport(linked=linked)
    assert gh.proof_run(pull) == (42, {"pull_request": 30})


@pytest.mark.parametrize(
    "field,value",
    [
        ("event", "push"),
        ("path", ".github/workflows/another.yml"),
        ("head_sha", "different"),
        ("head_branch", "another-branch"),
        ("head_repository", {"full_name": "mallory/fork"}),
        ("head_repository", None),
        ("repository", {"full_name": "mallory/repo"}),
        ("pull_requests", [{"number": 31}]),
        ("conclusion", "failure"),
        ("status", "in_progress"),
    ],
)
def test_fork_fallback_does_not_accept_unrelated_or_unsuccessful_runs(field, value):
    gh, pull, run, requests = transport()
    run[field] = value
    assert gh.proof_run(pull) is None
    assert len(requests) == 1  # Never download an artifact from a rejected run.


@pytest.mark.parametrize("number", [31, None])
def test_fork_fallback_requires_report_to_identify_the_same_pr(number):
    gh, pull, _, _ = transport(report_number=number)
    with pytest.raises(ValueError, match="identify this pull request"):
        gh.proof_run(pull)


def test_deleted_fork_cannot_match_an_unidentified_run():
    gh, pull, run, requests = transport()
    pull["head"]["repo"] = None
    run["head_repository"] = None
    assert gh.proof_run(pull) is None
    assert requests == []
