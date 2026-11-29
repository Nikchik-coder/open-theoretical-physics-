"""Load the approved collection of independent Lean projects."""

import json
from pathlib import Path

from open_theoretical_physics.adapters.json_repository import JsonProjectRepository
from open_theoretical_physics.domain import Project


def load_catalog(root: Path) -> dict[str, Project]:
    paths = json.loads((root / "research/catalog.json").read_text())["projects"]
    projects = {}
    declarations: set[str] = set()
    for relative in paths:
        path = (root / relative).resolve()
        if not path.is_relative_to(root.resolve()):
            raise ValueError("catalog path escapes repository")
        project = JsonProjectRepository().load(str(path))
        if project.id in projects:
            raise ValueError("duplicate catalog project")
        names = {t.proof_declaration for t in project.tasks}
        if declarations & names:
            raise ValueError("duplicate catalog declaration")
        declarations |= names
        projects[project.id] = project
    return projects


def proof_path(module: str) -> str:
    return "lean/" + module.replace(".", "/") + ".lean"
