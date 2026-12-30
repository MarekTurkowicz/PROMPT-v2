from app.shared.core.domain.exceptions import InvalidValueError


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


class InvalidFundingDatesError(InvalidValueError):
    code = "finance.invalid_funding_dates"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("dates", value, msg)
