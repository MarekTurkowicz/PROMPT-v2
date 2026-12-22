from app.shared.core.domain.error_kind import ErrorKind
from app.shared.core.domain.exceptions import DomainError, InvalidValueError


class InvalidCommentContentError(InvalidValueError):
    code = "task.invalid_comment_content"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("comment content", value, msg)


class InvalidEstimatedHoursError(InvalidValueError):
    code = "task.invalid_estimated_hours"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("estimated hours", value, msg)


class InvalidFileSizeError(InvalidValueError):
    code = "task.invalid_file_size"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("file size", value, msg)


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


class InvalidTaskStatusNameError(InvalidValueError):
    code = "task.invalid_status_name"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("status name", value, msg)


class InvalidDefaultTaskStatusError(InvalidValueError):
    code = "task.invalid_default_status"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("default status", value, msg)


class InvalidTaskStatusOrderError(InvalidValueError):
    code = "task.invalid_status_order"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("status order", value, msg)


class TaskStatusNotFoundError(DomainError):
    kind = ErrorKind.NOT_FOUND
    code = "task.status_not_found"

    def __init__(self, status_id: int) -> None:
        super().__init__(f"Task status {status_id} does not exist.", status_id=status_id)


class TaskStatusNameTakenError(DomainError):
    kind = ErrorKind.CONFLICT
    code = "task.status_name_taken"

    def __init__(self, name: str) -> None:
        super().__init__(f"The organization already has a task status named {name}.", name=name)


class DefaultTaskStatusRequiredError(DomainError):
    kind = ErrorKind.CONFLICT
    code = "task.default_status_required"

    def __init__(self, status_id: int) -> None:
        super().__init__(
            f"Task status {status_id} is the default one. Choose another default status first.",
            status_id=status_id,
        )


class InvalidTaskStatusError(InvalidValueError):
    code = "task.invalid_status"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("status", value, msg)


class InvalidParentTaskError(InvalidValueError):
    code = "task.invalid_parent_task"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("parent task", value, msg)


class TaskNotFoundError(DomainError):
    kind = ErrorKind.NOT_FOUND
    code = "task.task_not_found"

    def __init__(self, task_id: int) -> None:
        super().__init__(f"Task {task_id} does not exist.", task_id=task_id)
