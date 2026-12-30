from dataclasses import dataclass

from app.task.core.domain.entities.task import Task


@dataclass(frozen=True, slots=True)
class TaskDetails:
    """The counts cover subtasks of every level; `subtasks` are only the direct ones."""

    task: Task
    subtasks: tuple[Task, ...]
    subtask_count: int
    open_subtask_count: int
