from dataclasses import dataclass
from datetime import date, datetime

from app.project.core.domain.constants import MILESTONE_NAME_MAX_LENGTH, MILESTONE_POSITION_MAX
from app.project.core.domain.enums.milestone_status import MilestoneStatus
from app.project.core.domain.exceptions import InvalidMilestoneNameError
from app.shared.core.domain.constants import POSITION_MIN
from app.shared.core.domain.exceptions import InvalidPositionError


@dataclass(frozen=True, slots=True)
class Milestone:
    id: int | None
    project_id: int
    name: str
    status: MilestoneStatus = MilestoneStatus.PLANNED
    due_date: date | None = None
    position: int = POSITION_MIN
    created_at: datetime | None = None
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        name = self.name.strip()
        if not name or len(name) > MILESTONE_NAME_MAX_LENGTH:
            raise InvalidMilestoneNameError(
                self.name,
                f"must be between 1 and {MILESTONE_NAME_MAX_LENGTH} characters.",
            )
        object.__setattr__(self, "name", name)
        if not POSITION_MIN <= self.position <= MILESTONE_POSITION_MAX:
            raise InvalidPositionError(
                self.position,
                f"must be between {POSITION_MIN} and {MILESTONE_POSITION_MAX}.",
            )
