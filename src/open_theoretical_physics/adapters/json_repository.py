"""JSON storage. This adapter performs no external service calls."""

from pathlib import Path

from open_theoretical_physics.domain import Project


class JsonProjectRepository:
    def load(self, source: str) -> Project:
        try:
            return Project.model_validate_json(Path(source).read_text(encoding="utf-8"))
        except (OSError, UnicodeError) as error:
            raise ValueError(f"cannot read {source}: {error}") from error
