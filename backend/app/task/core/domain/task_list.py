from dataclasses import dataclass

from app.task.core.domain.entities.task import Task


@dataclass(frozen=True, slots=True)
class TaskListPage:
    items: tuple[Task, ...]
    total: int
