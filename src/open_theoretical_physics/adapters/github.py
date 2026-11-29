"""GitHub transport through gh (local login or job token); never runs PR code."""

import base64
import io
import json
import subprocess
import zipfile
from urllib.parse import quote


class GitHub:
    def __init__(self, repository: str) -> None:
        self.repository = repository

    def _request(self, path: str, method: str = "GET", data=None, *, paginate=False) -> bytes:
        arguments = ["gh", "api", path, "--method", method]
        if paginate:
            arguments.append("--paginate")
        if data is not None:
            arguments.extend(["--input", "-"])
        result = subprocess.run(
            arguments,
            input=json.dumps(data).encode() if data is not None else None,
            capture_output=True,
            timeout=90,
        )
        if result.returncode:
            raise ValueError(
                f"GitHub request failed ({method} {path}): "
                + result.stderr.decode(errors="replace")[-1500:]
            )
        return result.stdout

    def api(self, path: str, method: str = "GET", data=None):
        output = self._request(path, method, data)
        return json.loads(output) if output else None

    def pages(self, path: str) -> list:
        # gh 2.45 prints consecutive JSON arrays; --slurp requires newer gh.
        remaining = self._request(path, paginate=True).decode().strip()
        result = []
        decoder = json.JSONDecoder()
        while remaining:
            page, end = decoder.raw_decode(remaining)
            if not isinstance(page, list):
                raise ValueError("expected a paginated GitHub array")
            result.extend(page)
            remaining = remaining[end:].lstrip()
        return result

    def repo(self, suffix: str = "") -> str:
        return f"repos/{self.repository}{suffix}"

    def actor(self) -> str:
        return self.api("user")["login"]

    def head(self) -> str:
        return self.api(self.repo("/git/ref/heads/main"))["object"]["sha"]

    def dispatch(self, workflow: str) -> None:
        if workflow not in {"ci.yml", "coordinator.yml"}:
            raise ValueError("unsupported follow-up workflow")
        self.api(self.repo(f"/actions/workflows/{workflow}/dispatches"), "POST", {"ref": "main"})

    def issues(self) -> list[dict]:
        return self.pages(self.repo("/issues?state=all&labels=otp-task&per_page=100"))

    def comments(self, issue: int) -> list[dict]:
        return self.pages(self.repo(f"/issues/{issue}/comments?per_page=100"))

    def comment(self, issue: int, body: str, comment_id: int | None = None) -> dict:
        path = f"/issues/comments/{comment_id}" if comment_id else f"/issues/{issue}/comments"
        return self.api(self.repo(path), "PATCH" if comment_id else "POST", {"body": body})

    def project_issue(self, title: str, body: str) -> dict:
        return self.api(
            self.repo("/issues"),
            "POST",
            {
                "title": title,
                "body": body,
                "labels": ["otp-task"],
            },
        )

    def project_status(self, issue: dict, status: str, owner: str | None) -> None:
        current_labels = {label["name"] for label in issue["labels"]}
        current_owners = [user["login"] for user in issue.get("assignees", [])]
        desired_state = "closed" if status in {"accepted", "reviewed"} else "open"
        if (
            current_labels
            & {
                f"status:{s}"
                for s in (
                    "ready",
                    "blocked",
                    "accepted",
                    "reviewed",
                    "in-progress",
                    "in-review",
                    "awaiting-author",
                )
            }
            == {f"status:{status}"}
            and current_owners == ([owner] if owner else [])
            and issue["state"] == desired_state
        ):
            return
        labels = [
            label["name"] for label in issue["labels"] if not label["name"].startswith("status:")
        ]
        labels.append(f"status:{status}")
        data = {
            "labels": labels,
            "assignees": [owner] if owner else [],
            "state": desired_state,
        }
        self.api(self.repo(f"/issues/{issue['number']}"), "PATCH", data)

    def labels(self) -> None:
        existing = {label["name"] for label in self.pages(self.repo("/labels?per_page=100"))}
        colors = {
            "otp-task": "5319e7",
            "status:ready": "0e8a16",
            "status:blocked": "d4c5f9",
            "status:in-progress": "fbca04",
            "status:accepted": "0052cc",
            "status:in-review": "1d76db",
            "status:reviewed": "7057ff",
            "status:awaiting-author": "c2e0c6",
        }
        for name, color in colors.items():
            if name not in existing:
                self.api(self.repo("/labels"), "POST", {"name": name, "color": color})

    def pulls(self) -> list[dict]:
        return self.pages(self.repo("/pulls?state=open&base=main&per_page=100"))

    def pull(self, number: int) -> dict:
        return self.api(self.repo(f"/pulls/{number}"))

    def files(self, number: int) -> list[dict]:
        return self.pages(self.repo(f"/pulls/{number}/files?per_page=100"))

    def source(self, sha: str, path: str) -> str:
        data = self.api(self.repo(f"/contents/{quote(path, safe='/')}?ref={quote(sha)}"))
        if data.get("type") != "file" or data.get("size", 0) > 200_000:
            raise ValueError("proof source must be a regular file smaller than 200 KB")
        return base64.b64decode(data["content"]).decode()

    def proof_run(self, pull: dict) -> tuple[int, dict] | None:
        sha, number = pull["head"]["sha"], pull["number"]
        head_repository = (pull["head"].get("repo") or {}).get("full_name")
        if not head_repository or not pull["head"].get("ref"):
            return None
        data = self.api(self.repo(f"/actions/runs?event=pull_request&head_sha={sha}&per_page=100"))
        runs = [
            r
            for r in data["workflow_runs"]
            if r["event"] == "pull_request"
            and r["path"] == ".github/workflows/ci.yml"
            and r["head_sha"] == sha
            and r["repository"]["full_name"] == self.repository
            and (r.get("head_repository") or {}).get("full_name") == head_repository
            and r["head_branch"] == pull["head"]["ref"]
            # GitHub leaves this array empty for fork PRs. Bind those runs using
            # the exact fork, branch, commit and trusted report's PR number.
            and (not r["pull_requests"] or any(p["number"] == number for p in r["pull_requests"]))
        ]
        if not runs:
            return None
        run = max(runs, key=lambda r: r["id"])
        if run["status"] != "completed" or run["conclusion"] != "success":
            return None
        artifacts = self.api(self.repo(f"/actions/runs/{run['id']}/artifacts"))["artifacts"]
        artifacts = [a for a in artifacts if a["name"] == "lean-check" and not a["expired"]]
        if len(artifacts) != 1 or artifacts[0]["size_in_bytes"] > 4_000_000:
            raise ValueError("missing or oversized CI proof report")
        raw = self._request(self.repo(f"/actions/artifacts/{artifacts[0]['id']}/zip"))
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            info = archive.getinfo("lean-check.json")
            if info.file_size > 4_000_000:
                raise ValueError("oversized CI proof report")
            report = json.loads(archive.read(info))
        if report.get("pull_request") != number:
            raise ValueError("CI proof report does not identify this pull request")
        return run["id"], report

    def merge(self, number: int, sha: str) -> None:
        result = self.api(
            self.repo(f"/pulls/{number}/merge"),
            "PUT",
            {
                "sha": sha,
                "merge_method": "squash",
                "commit_title": f"Accept verified proof (#{number})",
                "commit_message": (
                    f"Lean-verified proof PR #{number} at {sha}. Expert review pending."
                ),
            },
        )
        if not result.get("merged"):
            raise ValueError("GitHub did not merge the checked commit")
