from app.shared.core.domain.exceptions import InvalidValueError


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
