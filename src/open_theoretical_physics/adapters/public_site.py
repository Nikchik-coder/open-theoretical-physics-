"""Read public coordination records and curated site content; never issue GitHub writes."""

import json
from datetime import datetime
from pathlib import Path

from open_theoretical_physics.adapters.github import GitHub
from open_theoretical_physics.coordination import (
    CoordinatorConfig,
    command,
    expired,
    milestone_update,
    read_state,
)
from open_theoretical_physics.coordinator import task_issues


def site_content(root: Path) -> dict:
    content = json.loads((root / "web/content.json").read_text())
    for material in content["projects"].values():
        path = (root / material["statements_path"]).resolve()
        if not path.is_relative_to((root / "lean").resolve()):
            raise ValueError("statement path escapes the Lean source tree")
        material["statements"] = path.read_text()
    rows = []
    for line in (root / "research/BACKLOG.md").read_text().splitlines():
        if line.startswith("| QG-"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) != 4:
                raise ValueError("unexpected backlog table format")
            rows.append(dict(zip(("id", "title", "context", "state"), cells, strict=True)))
    content["backlog"] = rows
    return content


class PublicGitHubSnapshot:
    def __init__(self, github: GitHub, config: CoordinatorConfig) -> None:
        self.github = github
        self.config = config

    def read(self, *, updated_at: str, proof_prs: list[int]) -> dict:
        tasks = {}
        events = []
        pulls = set(proof_prs)
        for key, issue in task_issues(self.github.issues(), self.config.operator).items():
            comments = self.github.comments(issue["number"])
            comment_id, state = read_state(key, comments, self.config)
            if comment_id is None:
                continue
            owner_comments = [
                c["created_at"]
                for c in comments
                if c["user"]["login"] == state.owner
                and (
                    key.split(":")[0] not in self.config.research_programs
                    or milestone_update(c["body"])
                )
            ]
            claim_expired = bool(state.owner) and expired(
                state,
                comments,
                datetime.fromisoformat(updated_at),
                self.config.research_policy()
                if key.split(":")[0] in self.config.research_programs
                else self.config,
                milestones=key.split(":")[0] in self.config.research_programs,
            )
            tasks[key] = {
                "issue": issue["number"],
                "status": "expired" if claim_expired else state.status,
                "owner": None if claim_expired else state.owner,
                "claimed_at": state.claimed_at,
                "last_activity_at": max(owner_comments, default=state.claimed_at),
                "accepted_pr": state.accepted_pr,
            }
            for comment in comments:
                cmd = command(comment["body"])
                if not cmd or comment["id"] not in state.handled:
                    continue
                # Handled requests may have been declined. Never present them as
                # successful assignments; the current trusted state decides ownership.
                events.append(
                    {
                        "id": f"comment-{comment['id']}",
                        "task": key,
                        "issue": issue["number"],
                        "comment": comment["id"],
                        "kind": {
                            "claim": "claim-requested",
                            "release": "release-requested",
                            "update": "progress-reported",
                        }[cmd[0]],
                        "actor": comment["user"]["login"],
                        "at": comment["created_at"],
                    }
                )
            if state.accepted_pr and key.split(":")[0] not in self.config.research_programs:
                pulls.add(state.accepted_pr)
        activity = []
        for number in sorted(pulls, reverse=True):
            pull = self.github.pull(number)
            if (
                pull.get("merged_at")
                and pull["base"]["repo"]["full_name"] == self.config.repository
                and pull["base"]["ref"] == "main"
            ):
                activity.append(
                    {
                        "pr": number,
                        "title": pull["title"],
                        "author": pull["user"]["login"],
                        "merged_at": pull["merged_at"],
                    }
                )
        return {"updated_at": updated_at, "tasks": tasks, "activity": activity, "events": events}
