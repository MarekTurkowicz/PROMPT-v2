from dataclasses import dataclass
from typing import ClassVar

from app.task.core.domain.constants import TASK_LIST_LIMIT_MAX, TASK_LIST_LIMIT_MIN
from app.task.core.domain.exceptions import InvalidTaskListLimitError


@dataclass(frozen=True, slots=True)
class TaskListLimit:
    MIN: ClassVar[int] = TASK_LIST_LIMIT_MIN
    MAX: ClassVar[int] = TASK_LIST_LIMIT_MAX

    value: int

    def __post_init__(self) -> None:
        if not self.MIN <= self.value <= self.MAX:
            raise InvalidTaskListLimitError(
                self.value,
                f"must be between {self.MIN} and {self.MAX}",
            )
