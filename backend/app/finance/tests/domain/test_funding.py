from datetime import date
from decimal import Decimal

import pytest

from app.finance.core.domain.constants import (
    FUNDING_AGREEMENT_NUMBER_MAX_LENGTH,
    FUNDING_FUNDER_MAX_LENGTH,
    FUNDING_NAME_MAX_LENGTH,
    FUNDING_PROGRAM_MAX_LENGTH,
)
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.core.domain.exceptions import (
    InvalidFundingAgreementNumberError,
    InvalidFundingAmountError,
    InvalidFundingDatesError,
    InvalidFundingFunderError,
    InvalidFundingNameError,
    InvalidFundingProgramError,
)
from app.shared.core.domain.exceptions import (
    InvalidCurrencyError,
    InvalidMoneyAmountError,
    InvalidValueError,
)


def make_funding(**overrides: object) -> Funding:
    fields: dict[str, object] = {
        "id": None,
        "organization_id": 1,
        "type": FundingType.GRANT,
        "name": "Culture grant",
        "amount_total": Decimal("30000.00"),
    }
    fields.update(overrides)
    return Funding(**fields)  # type: ignore[arg-type]


def test_strips_name_and_keeps_defaults() -> None:
    funding = make_funding(name="  Culture grant  ")

    assert funding.name == "Culture grant"
    assert funding.currency == "PLN"
    assert funding.funder == ""
    assert funding.start_date is None


def test_accepts_funding_without_organization() -> None:
    funding = make_funding(organization_id=None)

    assert funding.organization_id is None


@pytest.mark.parametrize("name", ["", "   ", "a" * (FUNDING_NAME_MAX_LENGTH + 1)])
def test_rejects_invalid_name(name: str) -> None:
    with pytest.raises(InvalidFundingNameError) as error:
        make_funding(name=name)
    assert error.value.code == "finance.invalid_funding_name"


@pytest.mark.parametrize(
    ("field", "max_length"),
    [
        ("name", FUNDING_NAME_MAX_LENGTH),
        ("funder", FUNDING_FUNDER_MAX_LENGTH),
        ("program", FUNDING_PROGRAM_MAX_LENGTH),
        ("agreement_number", FUNDING_AGREEMENT_NUMBER_MAX_LENGTH),
    ],
)
def test_accepts_text_at_max_length(field: str, max_length: int) -> None:
    funding = make_funding(**{field: "a" * max_length})

    assert getattr(funding, field) == "a" * max_length


@pytest.mark.parametrize(
    ("field", "max_length", "error_type", "code"),
    [
        ("funder", FUNDING_FUNDER_MAX_LENGTH, InvalidFundingFunderError, "finance.invalid_funding_funder"),
        (
            "program",
            FUNDING_PROGRAM_MAX_LENGTH,
            InvalidFundingProgramError,
            "finance.invalid_funding_program",
        ),
        (
            "agreement_number",
            FUNDING_AGREEMENT_NUMBER_MAX_LENGTH,
            InvalidFundingAgreementNumberError,
            "finance.invalid_funding_agreement_number",
        ),
    ],
)
def test_rejects_text_over_max_length(
    field: str,
    max_length: int,
    error_type: type[InvalidValueError],
    code: str,
) -> None:
    with pytest.raises(error_type) as error:
        make_funding(**{field: "a" * (max_length + 1)})
    assert error.value.code == code


@pytest.mark.parametrize("amount", [Decimal("0"), Decimal("-1.00"), Decimal("NaN")])
def test_rejects_amount_not_greater_than_zero(amount: Decimal) -> None:
    with pytest.raises(InvalidMoneyAmountError) as error:
        make_funding(amount_total=amount)
    assert error.value.code == "shared.invalid_money_amount"


@pytest.mark.parametrize(
    "amount",
    [Decimal("1.234"), Decimal("1000000000000"), Decimal("1E+12"), Decimal("1E+30"), Decimal("9" * 40)],
)
def test_rejects_amount_beyond_the_stored_precision(amount: Decimal) -> None:
    with pytest.raises(InvalidFundingAmountError) as error:
        make_funding(amount_total=amount)
    assert error.value.code == "finance.invalid_funding_amount"


@pytest.mark.parametrize(
    ("amount", "stored"),
    [
        (Decimal("100"), "100.00"),
        (Decimal("1.230"), "1.23"),
        (Decimal("999999999999.99"), "999999999999.99"),
    ],
)
def test_keeps_amount_with_two_decimal_places(amount: Decimal, stored: str) -> None:
    assert str(make_funding(amount_total=amount).amount_total) == stored


@pytest.mark.parametrize("currency", ["pln", "PL", "PLNX", ""])
def test_rejects_invalid_currency(currency: str) -> None:
    with pytest.raises(InvalidCurrencyError) as error:
        make_funding(currency=currency)
    assert error.value.code == "shared.invalid_currency"


def test_accepts_same_start_and_end_date() -> None:
    funding = make_funding(start_date=date(2026, 1, 1), end_date=date(2026, 1, 1))

    assert funding.end_date == date(2026, 1, 1)


def test_rejects_end_date_before_start_date() -> None:
    with pytest.raises(InvalidFundingDatesError) as error:
        make_funding(start_date=date(2026, 2, 1), end_date=date(2026, 1, 1))
    assert error.value.code == "finance.invalid_funding_dates"


def test_allows_reporting_deadline_without_period() -> None:
    funding = make_funding(reporting_deadline=date(2026, 6, 30))

    assert funding.reporting_deadline == date(2026, 6, 30)
