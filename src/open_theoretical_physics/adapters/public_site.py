"""Read public coordination records and curated site content; never issue GitHub writes."""

import json
from pathlib import Path

from open_theoretical_physics.adapters.github import GitHub
from open_theoretical_physics.coordination import CoordinatorConfig, read_state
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
        pulls = set(proof_prs)
        for key, issue in task_issues(self.github.issues(), self.config.operator).items():
            comment_id, state = read_state(
                key, self.github.comments(issue["number"]), self.config.operator
            )
            if comment_id is None:
                continue
            tasks[key] = {
                "issue": issue["number"],
                "status": state.status,
                "owner": state.owner,
                "accepted_pr": state.accepted_pr,
            }
            if state.accepted_pr:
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
        return {"updated_at": updated_at, "tasks": tasks, "activity": activity}
