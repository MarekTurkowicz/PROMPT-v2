from dataclasses import dataclass

from app.project.core.domain.enums.status_category import StatusCategory
from app.task.core.domain.constants import TASK_STATUS_DEFAULT_COLOR


@dataclass(frozen=True, slots=True)
class CreateTaskStatusCommand:
    organization_id: int
    name: str
    category: StatusCategory
    color: str = TASK_STATUS_DEFAULT_COLOR
    is_default: bool = False
