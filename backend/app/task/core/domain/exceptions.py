from app.shared.core.domain.error_kind import ErrorKind
from app.shared.core.domain.exceptions import DomainError, InvalidValueError


class InvalidEstimatedHoursError(InvalidValueError):
    code = "task.invalid_estimated_hours"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("estimated hours", value, msg)


class InvalidHoursError(InvalidValueError):
    code = "task.invalid_hours"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("hours", value, msg)


class InvalidPriorityError(InvalidValueError):
    code = "task.invalid_priority"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("priority", value, msg)


class InvalidTaskTitleError(InvalidValueError):
    code = "task.invalid_title"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("title", value, msg)


class InvalidTaskDatesError(InvalidValueError):
    code = "task.invalid_dates"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("dates", value, msg)


class TaskNotFoundError(DomainError):
    kind = ErrorKind.NOT_FOUND
    code = "task.task_not_found"

    def __init__(self, task_id: int) -> None:
        super().__init__(f"Task {task_id} does not exist.", task_id=task_id)
