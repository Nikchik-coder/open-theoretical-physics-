"""Read versioned preparation contracts and reviewed artifacts; never execute submissions."""

import hashlib
import json
import re
from pathlib import Path

from open_theoretical_physics.domain import (
    ResearchApproval,
    ResearchProgram,
    ResearchReview,
    ResearchReviewPacket,
    ResearchSubmission,
    decomposition_approval_status,
)
from open_theoretical_physics.domain import (
    validate_research_submission as validate_submission,
)


def read_record(root: Path, relative: str, directory: str) -> bytes:
    path = root / relative
    if (
        path.is_symlink()
        or not path.resolve().is_relative_to((root / directory).resolve())
        or not path.is_file()
        or path.stat().st_size > 200_000
    ):
        raise ValueError(f"expected a regular research record under {directory}: {relative}")
    return path.read_bytes()


def load_research(root: Path) -> dict[str, ResearchProgram]:
    path = root / "research/preparation.json"
    if not path.exists():
        return {}
    catalog = json.loads(path.read_text())
    if set(catalog) != {"schema_version", "programs"} or catalog["schema_version"] != (
        "research-preparation/1"
    ):
        raise ValueError("invalid research preparation catalog")
    programs = {}
    for relative in catalog["programs"]:
        program = ResearchProgram.model_validate_json(
            read_record(root, relative, "research/programs")
        )
        if relative != f"research/programs/{program.id}-v{program.version}.json":
            raise ValueError("program path must identify its immutable contract version")
        if program.id in programs:
            raise ValueError("duplicate research program")
        programs[program.id] = program
    return programs


def review_contract_hashes(root: Path, programs: dict) -> dict[str, str]:
    return {
        program.id: hashlib.sha256(
            read_record(
                root, f"research/programs/{program.id}-v{program.version}.json", "research/programs"
            )
        ).hexdigest()
        for program in programs.values()
    }


def local_review_packet(root: Path, repository: str, relative: str) -> ResearchReviewPacket:
    programs = load_research(root)
    raw = read_record(root, relative, "research/submissions")
    submission = ResearchSubmission.model_validate_json(raw)
    if submission.program not in programs:
        raise ValueError("unknown research program")
    return ResearchReviewPacket(
        repository=repository,
        submission_path=relative,
        submission_sha256=hashlib.sha256(raw).hexdigest(),
        program_sha256=review_contract_hashes(root, programs)[submission.program],
        program=programs[submission.program],
        submission=submission,
    )


def local_review_queue(root: Path, repository: str) -> list[dict]:
    programs = load_research(root)
    return [
        {
            "submission": record["path"],
            "sha256": record["sha256"],
            "status": (
                "needs-review"
                if record["submission"]["program_version"]
                == programs[record["submission"]["program"]].version
                else "historical-contract"
            ),
        }
        for record in research_records(root, programs, repository)
        if record["review"] is None
    ]


def research_records(root: Path, programs: dict, repository: str) -> list[dict]:
    submissions = {}
    contracts = {}
    for path in sorted((root / "research/submissions").rglob("*.json")):
        relative = path.relative_to(root).as_posix()
        raw = read_record(root, relative, "research/submissions")
        submission = ResearchSubmission.model_validate_json(raw)
        if submission.program not in programs or (
            submission.program_version > programs[submission.program].version
        ):
            raise ValueError("submission names an unknown or future program version")
        historical = ResearchProgram.model_validate_json(
            read_record(
                root,
                f"research/programs/{submission.program}-v{submission.program_version}.json",
                "research/programs",
            )
        )
        validate_submission(submission, {historical.id: historical})
        contracts[relative] = historical
        if relative != submission.path:
            raise ValueError("submission path must match its program, task, author and attempt")
        submissions[relative] = {
            "path": relative,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "submission": submission.model_dump(mode="json"),
            "review": None,
            "author_approval": None,
        }
    for record in submissions.values():
        submission = record["submission"]
        for previous in submission["supersedes"]:
            other = submissions.get(previous)
            if (
                other is None
                or previous == record["path"]
                or any(
                    other["submission"][k] != submission[k] for k in ("program", "task", "author")
                )
                or other["submission"]["attempt"] >= submission["attempt"]
            ):
                raise ValueError("superseded attempt must be an earlier attempt by the same author")
    for path in sorted((root / "research/reviews").rglob("*.json")):
        review = ResearchReview.model_validate_json(
            read_record(root, path.relative_to(root).as_posix(), "research/reviews")
        )
        record = submissions.get(review.submission)
        if record is None or review.submission_sha256 != record["sha256"]:
            raise ValueError("review does not bind the exact submitted artifact")
        submission = record["submission"]
        task = next(t for t in contracts[review.submission].tasks if t.id == submission["task"])
        if review.reviewer != task.reviewer or review.reviewer == submission["author"]:
            raise ValueError("review requires the assigned reviewer and cannot be a self-review")
        if not re.fullmatch(
            rf"https://github\.com/{re.escape(repository)}/(?:issues|pull)/[1-9][0-9]*"
            r"#(?:issuecomment|discussion_r|pullrequestreview)-[1-9][0-9]*",
            review.reference,
        ):
            raise ValueError("review needs a public comment reference in this repository")
        if record["review"] is not None:
            raise ValueError("one current review record per submission; retain revisions in Git")
        record["review"] = review.model_dump(mode="json")
    for path in sorted((root / "research/approvals").rglob("*.json")):
        approval = ResearchApproval.model_validate_json(
            read_record(root, path.relative_to(root).as_posix(), "research/approvals")
        )
        record = submissions.get(approval.submission)
        if record is None or approval.submission_sha256 != record["sha256"]:
            raise ValueError("author approval does not bind the exact submitted artifact")
        program = contracts[approval.submission]
        task = next(t for t in program.tasks if t.id == record["submission"]["task"])
        if (
            program.intake is None
            or approval.researcher != program.intake.researcher
            or task.kind != "decomposition"
        ):
            raise ValueError("decomposition approval requires the originating researcher")
        if not re.fullmatch(
            rf"https://github\.com/{re.escape(repository)}/(?:issues|pull)/[1-9][0-9]*"
            r"#(?:issuecomment|discussion_r|pullrequestreview)-[1-9][0-9]*",
            approval.reference,
        ):
            raise ValueError("author approval needs a public comment reference in this repository")
        if record["author_approval"] is not None:
            raise ValueError("one current author approval per submission; retain revisions in Git")
        record["author_approval"] = approval.model_dump(mode="json")
    for path, record in submissions.items():
        record["author_approval_status"] = decomposition_approval_status(record, contracts[path])
    return list(submissions.values())
