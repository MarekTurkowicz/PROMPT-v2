from dataclasses import dataclass

from app.project.core.domain.enums.status_category import StatusCategory
from app.project.core.domain.value_objects.color import Color
from app.shared.core.domain.value_objects.position import Position
from app.task.core.domain.constants import TASK_STATUS_NAME_MAX_LENGTH
from app.task.core.domain.exceptions import (
    InvalidDefaultTaskStatusError,
    InvalidTaskStatusNameError,
)


@dataclass(frozen=True, slots=True)
class TaskStatus:
    id: int | None
    organization_id: int
    category: StatusCategory
    name: str
    color: Color
    position: Position
    is_default: bool = False
    is_active: bool = True

    def __post_init__(self) -> None:
        name = self.name.strip()
        if not name or len(name) > TASK_STATUS_NAME_MAX_LENGTH:
            raise InvalidTaskStatusNameError(
                self.name, f"must be between 1 and {TASK_STATUS_NAME_MAX_LENGTH} characters."
            )
        object.__setattr__(self, "name", name)
        if self.is_default and not self.is_active:
            raise InvalidDefaultTaskStatusError(name, "must be active.")
        # New tasks get the default status, so it decides where their work starts.
        if self.is_default and self.category is not StatusCategory.TODO:
            raise InvalidDefaultTaskStatusError(name, "must be in the todo category.")
