from dataclasses import dataclass
from datetime import date

from app.project.core.domain.enums.project_status import ProjectStatus


@dataclass(frozen=True, slots=True)
class CreateProjectCommand:
    organization_id: int
    owner_id: int
    name: str
    description: str = ""
    status: ProjectStatus = ProjectStatus.PLANNED
    start_date: date | None = None
    end_date: date | None = None
