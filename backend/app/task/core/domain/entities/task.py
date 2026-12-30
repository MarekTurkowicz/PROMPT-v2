from dataclasses import dataclass, replace
from datetime import date, datetime
from typing import Self

from app.project.core.domain.enums.status_category import StatusCategory
from app.task.core.domain.constants import TASK_DESCRIPTION_MAX_LENGTH, TASK_TITLE_MAX_LENGTH
from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.domain.exceptions import (
    InvalidTaskDatesError,
    InvalidTaskDescriptionError,
    InvalidTaskTitleError,
)
from app.task.core.domain.task_overdue import task_is_overdue
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority


@dataclass(frozen=True, slots=True)
class Task:
    id: int | None
    project_id: int
    status_id: int | None
    status_category: StatusCategory
    title: str
    priority: Priority
    description: str = ""
    project_funding_id: int | None = None
    milestone_id: int | None = None
    parent_id: int | None = None
    template_id: int | None = None
    group_id: int | None = None
    start_date: date | None = None
    due_date: date | None = None
    est_hours: EstimatedHours | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    previous_status_name: str = ""
    created_by_id: int | None = None

    def __post_init__(self) -> None:
        title = self.title.strip()
        if not title or len(title) > TASK_TITLE_MAX_LENGTH:
            raise InvalidTaskTitleError(
                self.title,
                f"must be between 1 and {TASK_TITLE_MAX_LENGTH} characters.",
            )
        object.__setattr__(self, "title", title)
        if len(self.description) > TASK_DESCRIPTION_MAX_LENGTH:
            raise InvalidTaskDescriptionError(
                f"{len(self.description)} characters",
                f"must be at most {TASK_DESCRIPTION_MAX_LENGTH} characters.",
            )
        if self.start_date is not None and self.due_date is not None and self.due_date < self.start_date:
            raise InvalidTaskDatesError(
                (self.start_date, self.due_date),
                "due date must be on or after the start date.",
            )

    def with_status(self, status: TaskStatus) -> Self:
        return replace(self, status_id=status.id, status_category=status.category, previous_status_name="")

    def is_overdue(self, today: date) -> bool:
        return task_is_overdue(self.due_date, today)
