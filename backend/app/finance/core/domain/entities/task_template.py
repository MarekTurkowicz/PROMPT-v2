from dataclasses import dataclass

from app.finance.core.domain.exceptions import (
    InvalidTaskTemplateDescriptionError,
    InvalidTaskTemplateTitleError,
)
from app.finance.core.domain.value_objects.due_days import DueDays
from app.project.core.domain.enums.status_category import StatusCategory
from app.task.core.domain.constants import TASK_DESCRIPTION_MAX_LENGTH, TASK_TITLE_MAX_LENGTH
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority


@dataclass(frozen=True, slots=True)
class TaskTemplate:
    """
    A mandatory requirement of a funding; attaching the funding to a project copies it into a task.
    The fields are named as in the task. Only the due date differs: the template knows just the
    number of days, counted from the day the funding is attached.
    """

    id: int | None
    funding_id: int
    title: str
    priority: Priority
    status_id: int | None = None
    status_category: StatusCategory = StatusCategory.TODO
    description: str = ""
    est_hours: EstimatedHours | None = None
    due_days: DueDays | None = None

    def __post_init__(self) -> None:
        # Both texts are copied into the task, so they follow its limits.
        title = self.title.strip()
        if not title or len(title) > TASK_TITLE_MAX_LENGTH:
            raise InvalidTaskTemplateTitleError(
                self.title,
                f"must be between 1 and {TASK_TITLE_MAX_LENGTH} characters.",
            )
        object.__setattr__(self, "title", title)
        if len(self.description) > TASK_DESCRIPTION_MAX_LENGTH:
            raise InvalidTaskTemplateDescriptionError(
                f"{len(self.description)} characters",
                f"must be at most {TASK_DESCRIPTION_MAX_LENGTH} characters.",
            )
