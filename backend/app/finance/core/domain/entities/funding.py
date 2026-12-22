from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from app.finance.core.domain.constants import (
    DEFAULT_CURRENCY,
    FUNDING_AGREEMENT_NUMBER_MAX_LENGTH,
    FUNDING_AMOUNT_DECIMAL_PLACES,
    FUNDING_AMOUNT_MAX_DIGITS,
    FUNDING_FUNDER_MAX_LENGTH,
    FUNDING_NAME_MAX_LENGTH,
    FUNDING_PROGRAM_MAX_LENGTH,
)
from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.core.domain.exceptions import (
    InvalidFundingAgreementNumberError,
    InvalidFundingAmountError,
    InvalidFundingDatesError,
    InvalidFundingFunderError,
    InvalidFundingNameError,
    InvalidFundingProgramError,
)
from app.shared.core.domain.value_objects.money import Currency, Money


@dataclass(frozen=True, slots=True)
class Funding:
    id: int | None
    organization_id: int | None
    type: FundingType
    name: str
    amount_total: Decimal
    currency: str = DEFAULT_CURRENCY
    funder: str = ""
    program: str = ""
    agreement_number: str = ""
    start_date: date | None = None
    end_date: date | None = None
    reporting_deadline: date | None = None
    description: str = ""
    created_at: datetime | None = None

    def __post_init__(self) -> None:
        name = self.name.strip()
        if not name or len(name) > FUNDING_NAME_MAX_LENGTH:
            raise InvalidFundingNameError(
                self.name,
                f"must be between 1 and {FUNDING_NAME_MAX_LENGTH} characters.",
            )
        object.__setattr__(self, "name", name)

        if len(self.funder) > FUNDING_FUNDER_MAX_LENGTH:
            raise InvalidFundingFunderError(
                self.funder,
                f"must be at most {FUNDING_FUNDER_MAX_LENGTH} characters.",
            )
        if len(self.program) > FUNDING_PROGRAM_MAX_LENGTH:
            raise InvalidFundingProgramError(
                self.program,
                f"must be at most {FUNDING_PROGRAM_MAX_LENGTH} characters.",
            )
        if len(self.agreement_number) > FUNDING_AGREEMENT_NUMBER_MAX_LENGTH:
            raise InvalidFundingAgreementNumberError(
                self.agreement_number,
                f"must be at most {FUNDING_AGREEMENT_NUMBER_MAX_LENGTH} characters.",
            )

        # The entity keeps amount and currency as separate fields like the table; Money only validates them.
        Money(self.amount_total, Currency(self.currency))
        # The magnitude is checked first: quantize fails on numbers longer than the decimal context.
        too_large = self.amount_total.adjusted() >= FUNDING_AMOUNT_MAX_DIGITS - FUNDING_AMOUNT_DECIMAL_PLACES
        amount_total = (
            self.amount_total
            if too_large
            else self.amount_total.quantize(Decimal(1).scaleb(-FUNDING_AMOUNT_DECIMAL_PLACES))
        )
        if too_large or amount_total != self.amount_total:
            raise InvalidFundingAmountError(
                self.amount_total,
                f"must have at most {FUNDING_AMOUNT_MAX_DIGITS - FUNDING_AMOUNT_DECIMAL_PLACES} digits"
                f" before and {FUNDING_AMOUNT_DECIMAL_PLACES} after the decimal point.",
            )
        object.__setattr__(self, "amount_total", amount_total)

        if self.start_date is not None and self.end_date is not None and self.end_date < self.start_date:
            raise InvalidFundingDatesError(
                (self.start_date, self.end_date),
                "end date must be on or after the start date.",
            )
