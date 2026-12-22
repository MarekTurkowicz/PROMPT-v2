from app.shared.core.domain.error_kind import ErrorKind
from app.shared.core.domain.exceptions import DomainError, InvalidValueError


class InvalidColorError(InvalidValueError):
    code = "project.invalid_color"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("color", value, msg)


class InvalidProjectNameError(InvalidValueError):
    code = "project.invalid_name"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("name", value, msg)


class InvalidProjectDatesError(InvalidValueError):
    code = "project.invalid_dates"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("dates", value, msg)


class InvalidProjectOwnerError(InvalidValueError):
    code = "project.invalid_owner"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("owner", value, msg)


class ProjectNotFoundError(DomainError):
    kind = ErrorKind.NOT_FOUND
    code = "project.project_not_found"

    def __init__(self, project_id: int) -> None:
        super().__init__(f"Project {project_id} does not exist.", project_id=project_id)


class ProjectReadOnlyError(DomainError):
    kind = ErrorKind.CONFLICT
    code = "project.project_read_only"

    def __init__(self, project_id: int) -> None:
        super().__init__(
            f"Project {project_id} is closed, cancelled or archived, so it is read-only.",
            project_id=project_id,
        )
