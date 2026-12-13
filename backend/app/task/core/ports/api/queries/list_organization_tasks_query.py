from dataclasses import dataclass

from app.task.core.domain.constants import (
    DEFAULT_TASK_LIST_LIMIT_VALUE,
    TASK_LIST_OFFSET_MIN,
)


@dataclass(frozen=True, slots=True)
class ListOrganizationTasksQuery:
    organization_id: int
    project_id: int | None = None
    overdue: bool | None = None
    limit: int = DEFAULT_TASK_LIST_LIMIT_VALUE
    offset: int = TASK_LIST_OFFSET_MIN
