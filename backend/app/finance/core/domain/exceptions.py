from app.shared.core.domain.error_kind import ErrorKind
from app.shared.core.domain.exceptions import DomainError, InvalidValueError


class InvalidDueDaysError(InvalidValueError):
    code = "finance.invalid_due_days"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("due days", value, msg)


class InvalidFundingNameError(InvalidValueError):
    code = "finance.invalid_funding_name"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("name", value, msg)


class InvalidFundingFunderError(InvalidValueError):
    code = "finance.invalid_funding_funder"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("funder", value, msg)


class InvalidFundingProgramError(InvalidValueError):
    code = "finance.invalid_funding_program"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("program", value, msg)


class InvalidFundingAgreementNumberError(InvalidValueError):
    code = "finance.invalid_funding_agreement_number"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("agreement number", value, msg)


class InvalidFundingAmountError(InvalidValueError):
    code = "finance.invalid_funding_amount"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("amount total", value, msg)


class InvalidFundingDatesError(InvalidValueError):
    code = "finance.invalid_funding_dates"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("dates", value, msg)


class FundingNotFoundError(DomainError):
    kind = ErrorKind.NOT_FOUND
    code = "finance.funding_not_found"

    def __init__(self, funding_id: int) -> None:
        super().__init__(f"Funding {funding_id} does not exist.", funding_id=funding_id)


class FundingInUseError(DomainError):
    kind = ErrorKind.CONFLICT
    code = "finance.funding_in_use"

    def __init__(self) -> None:
        super().__init__("A funding is or was attached to a project and cannot be deleted.")


class InvalidTaskTemplateTitleError(InvalidValueError):
    code = "finance.invalid_task_template_title"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("title", value, msg)


class InvalidTaskTemplateDescriptionError(InvalidValueError):
    code = "finance.invalid_task_template_description"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("description", value, msg)


class TaskTemplateNotFoundError(DomainError):
    kind = ErrorKind.NOT_FOUND
    code = "finance.task_template_not_found"

    def __init__(self, task_template_id: int) -> None:
        super().__init__(
            f"Task template {task_template_id} does not exist.", task_template_id=task_template_id
        )
