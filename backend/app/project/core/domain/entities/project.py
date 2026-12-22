from dataclasses import dataclass
from datetime import date, datetime

from app.project.core.domain.constants import PROJECT_NAME_MAX_LENGTH
from app.project.core.domain.enums.project_status import ProjectStatus
from app.project.core.domain.exceptions import InvalidProjectDatesError, InvalidProjectNameError


@dataclass(frozen=True, slots=True)
class Project:
    id: int | None
    organization_id: int
    owner_id: int
    name: str
    status: ProjectStatus
    description: str = ""
    start_date: date | None = None
    end_date: date | None = None
    hidden_status_ids: tuple[int, ...] = ()
    created_at: datetime | None = None
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        name = self.name.strip()
        if not name or len(name) > PROJECT_NAME_MAX_LENGTH:
            raise InvalidProjectNameError(
                self.name,
                f"must be between 1 and {PROJECT_NAME_MAX_LENGTH} characters.",
            )
        object.__setattr__(self, "name", name)
        if self.start_date is not None and self.end_date is not None and self.end_date < self.start_date:
            raise InvalidProjectDatesError(
                (self.start_date, self.end_date),
                "end date must be on or after the start date.",
            )
