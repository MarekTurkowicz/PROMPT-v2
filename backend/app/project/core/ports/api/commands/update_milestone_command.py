from dataclasses import dataclass
from datetime import date

from app.project.core.domain.enums.milestone_status import MilestoneStatus
from app.shared.core.ports.api.unset import UNSET, Unset


@dataclass(frozen=True, slots=True)
class UpdateMilestoneCommand:
    organization_id: int
    project_id: int
    milestone_id: int
    name: str | Unset = UNSET
    status: MilestoneStatus | Unset = UNSET
    due_date: date | None | Unset = UNSET
    position: int | Unset = UNSET
