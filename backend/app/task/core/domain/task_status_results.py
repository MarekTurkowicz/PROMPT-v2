from dataclasses import dataclass

from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.domain.enums.task_status_skip_reason import TaskStatusSkipReason


@dataclass(frozen=True, slots=True)
class TaskStatusListItem:
    status: TaskStatus
    task_count: int


@dataclass(frozen=True, slots=True)
class SkippedTaskStatus:
    status_id: int
    reason: TaskStatusSkipReason


@dataclass(frozen=True, slots=True)
class DeleteTaskStatusesResult:
    deleted_status_ids: tuple[int, ...]
    archived_status_ids: tuple[int, ...]
    tasks_without_status: int
    skipped: tuple[SkippedTaskStatus, ...]
    suggested_default_status_id: int | None = None
