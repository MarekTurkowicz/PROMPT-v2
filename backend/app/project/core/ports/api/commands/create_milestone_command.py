from dataclasses import dataclass
from datetime import date

from app.project.core.domain.enums.milestone_status import MilestoneStatus
from app.shared.core.domain.constants import POSITION_MIN


@dataclass(frozen=True, slots=True)
class CreateMilestoneCommand:
    organization_id: int
    project_id: int
    name: str
    status: MilestoneStatus = MilestoneStatus.PLANNED
    due_date: date | None = None
    position: int = POSITION_MIN
