"""Read research PR data at immutable revisions; never check out or execute it."""

import hashlib
import json
import re

from open_theoretical_physics.domain import (
    ResearchReviewPacket,
    ResearchSubmission,
    ReviewGitHubReader,
)


def pull_review_queue(github: ReviewGitHubReader, limit: int) -> dict:
    if not 1 <= limit <= 25:
        raise ValueError("review queue scan limit must be between 1 and 25")
    pulls = github.pulls()
    candidates = []
    for pull in pulls[:limit]:
        artifacts = [
            change["filename"]
            for change in github.files(pull["number"])
            if change["filename"].startswith("research/submissions/")
        ]
        if artifacts:
            candidates.append(
                {
                    "pull": pull["number"],
                    "head": pull["head"]["sha"],
                    "draft": pull["draft"],
                    "artifacts": artifacts,
                    "status": "needs-triage; artifact not yet validated",
                }
            )
    return {"candidates": candidates, "unscanned_pulls": max(len(pulls) - limit, 0)}


def pull_review_packet(
    github: ReviewGitHubReader,
    repository: str,
    programs: dict,
    hashes: dict,
    number: int,
) -> ResearchReviewPacket:
    if number < 1:
        raise ValueError("PR number must be positive")
    pull = github.pull(number)
    if pull["state"] != "open" or pull["base"]["ref"] != "main":
        raise ValueError("review requires an open PR targeting main")
    head = pull["head"]["sha"]
    if not re.fullmatch(r"[a-f0-9]{40}", head):
        raise ValueError("review requires an exact PR head revision")
    author = pull["user"]["login"]
    changes = github.files(number)
    if len(changes) != pull["changed_files"] or len(changes) != 2:
        raise ValueError("review one new research artifact and its attempt record per PR")
    refs = re.findall(r"\bRefs\s+#([0-9]+)\b", pull.get("body") or "", re.I)
    if len(refs) != 1:
        raise ValueError("research PR must contain one Refs #<task-issue>")
    attempt_pattern = rf"attempts/{refs[0]}-{re.escape(author)}-[0-9]+/result\.md"
    artifacts, attempts = [], []
    for change in changes:
        path = change["filename"]
        if change["status"] != "added":
            raise ValueError(
                "review submissions add attempts; changed or deleted files are blocked"
            )
        if path.startswith("research/submissions/") and path.endswith(".json"):
            artifacts.append(path)
        elif re.fullmatch(attempt_pattern, path):
            attempts.append(path)
        else:
            raise ValueError("PR contains protected or unrelated changes")
    if len(artifacts) != 1 or len(attempts) != 1:
        raise ValueError("expected one artifact and one attributed attempt")
    raw = github.source(head, artifacts[0]).encode()
    if len(raw) > 200_000:
        raise ValueError("research artifact exceeds 200 KB")
    submission = ResearchSubmission.model_validate_json(raw)
    if submission.author != author or submission.program not in programs:
        raise ValueError("artifact must name a known program and match the PR author")
    program = programs[submission.program]
    contract_path = f"research/programs/{program.id}-v{program.version}.json"
    base = pull["base"]["sha"]
    catalog = json.loads(github.source(base, "research/preparation.json"))
    if (
        catalog.get("schema_version") != "research-preparation/1"
        or contract_path not in catalog.get("programs", [])
        or hashlib.sha256(github.source(base, contract_path).encode()).hexdigest()
        != hashes[program.id]
    ):
        raise ValueError("trusted contract differs from the PR base; synchronize upstream main")
    attempt = github.source(head, attempts[0])
    if len(attempt.encode()) > 200_000:
        raise ValueError("attempt record exceeds 200 KB")
    packet = ResearchReviewPacket(
        repository=repository,
        submission_path=artifacts[0],
        submission_sha256=hashlib.sha256(raw).hexdigest(),
        program_sha256=hashes[submission.program],
        program=programs[submission.program],
        submission=submission,
        pull_number=number,
        pull_head=head,
        attempt_record=attempt,
    )
    latest = github.pull(number)
    if (
        latest["head"]["sha"] != head
        or latest["state"] != "open"
        or latest["base"]["sha"] != base
        or latest["base"]["ref"] != "main"
    ):
        raise ValueError("PR changed while preparing the review; refresh the packet")
    return packet
