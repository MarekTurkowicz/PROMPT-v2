from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from app.annotation.core.domain.constants import COMMENT_CONTENT_MAX_LENGTH
from app.annotation.core.domain.value_objects.comment_content import CommentContent
from app.annotation.core.domain.value_objects.file_size import FileSize
from app.finance.core.domain.value_objects.due_days import DueDays
from app.project.core.domain.value_objects.color import Color
from app.shared.core.domain.exceptions import InvalidEmailError, InvalidValueError
from app.shared.core.domain.value_objects.email import Email
from app.shared.core.domain.value_objects.money import Currency, Money
from app.shared.core.domain.value_objects.position import Position
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.hours import Hours
from app.task.core.domain.value_objects.priority import Priority


@pytest.mark.parametrize(
    ("factory", "value"),
    [
        (Priority, 0),
        (Priority, 6),
        (Position, -1),
        (DueDays, -1),
        (EstimatedHours, Decimal(0)),
        (EstimatedHours, Decimal("NaN")),
        (Hours, Decimal("-1")),
        (Hours, Decimal("Infinity")),
        (FileSize, 0),
        (Currency, "pln"),
        (Currency, "PLNX"),
        (Color, "#12345"),
        (Color, "red"),
        (CommentContent, ""),
        (CommentContent, "  "),
        (CommentContent, "x" * (COMMENT_CONTENT_MAX_LENGTH + 1)),
    ],
)
def test_rejects_invalid_value(factory: type, value: object) -> None:
    with pytest.raises(InvalidValueError):
        factory(value)


@pytest.mark.parametrize(
    ("factory", "value", "code"),
    [
        (Priority, 0, "task.invalid_priority"),
        (Position, -1, "shared.invalid_position"),
        (DueDays, -1, "finance.invalid_due_days"),
        (EstimatedHours, Decimal(0), "task.invalid_estimated_hours"),
        (Hours, Decimal("-1"), "task.invalid_hours"),
        (FileSize, 0, "annotation.invalid_file_size"),
        (Currency, "pln", "shared.invalid_currency"),
        (Color, "red", "project.invalid_color"),
        (CommentContent, "", "annotation.invalid_comment_content"),
    ],
)
def test_rejected_value_has_its_own_error_code(factory: type, value: object, code: str) -> None:
    with pytest.raises(InvalidValueError) as error:
        factory(value)
    assert error.value.code == code


@pytest.mark.parametrize(
    ("factory", "value"),
    [
        (Priority, 1),
        (Priority, 5),
        (Position, 0),
        (DueDays, 0),
        (EstimatedHours, Decimal("0.01")),
        (Hours, Decimal("8")),
        (FileSize, 1),
        (Currency, "PLN"),
        (Color, "#a1B2c3"),
        (CommentContent, "x"),
        (CommentContent, "x" * COMMENT_CONTENT_MAX_LENGTH),
    ],
)
def test_accepts_valid_value(factory: type, value: object) -> None:
    assert factory(value).value == value


def test_money_needs_a_positive_amount() -> None:
    with pytest.raises(InvalidValueError) as error:
        Money(Decimal(0), Currency("PLN"))
    assert error.value.code == "shared.invalid_money_amount"
    assert Money(Decimal("10.50"), Currency("PLN")).amount == Decimal("10.50")


def test_email_is_stripped_and_lowercased() -> None:
    assert Email(" Jan@X.pl ").value == "jan@x.pl"


@pytest.mark.parametrize(
    "address",
    [
        "jan@x.pl",
        "Jan.Kowalski@Example.PL",
        "jan+tag@sub.example.co.uk",
        "o'brien@example.com",
        "a_b-c%d@ex-ample.org",
        "123@123.pl",
        "jan@żółć.pl",
        "jan@xn--kda4b0koi.pl",
        "jan@example.xn--p1ai",
        f"{'a' * 64}@{'b' * 63}.pl",
        "",
        "jan",
        "jan@",
        "@x.pl",
        "jan@x",
        "jan@@x.pl",
        "jan@x@y.pl",
        "jan kowalski@x.pl",
        "jan@x .pl",
        ".jan@x.pl",
        "jan.@x.pl",
        "jan..kowalski@x.pl",
        "jan@.x.pl",
        "jan@x..pl",
        "jan@-x.pl",
        "jan@x-.pl",
        "jan@x_y.pl",
        "jan@x.p",
        "jan@x.p1",
        "jan@x.123",
        "jan,kowalski@x.pl",
        "<jan@x.pl>",
        "żaneta@x.pl",
        f"jan@{'b' * 64}.pl",
    ],
)
def test_email_accepts_the_same_addresses_as_django(address: str) -> None:
    try:
        validate_email(address)
        django_accepts = True
    except ValidationError:
        django_accepts = False
    try:
        Email(address)
        domain_accepts = True
    except InvalidEmailError:
        domain_accepts = False
    assert domain_accepts == django_accepts


def test_email_longer_than_the_limit_is_rejected() -> None:
    domain = f"{'b' * 63}.{'c' * 63}.{'d' * 63}.pl"
    local = "a" * (Email.MAX_LENGTH - len(domain) - 1)
    assert len(Email(f"{local}@{domain}").value) == Email.MAX_LENGTH
    with pytest.raises(InvalidEmailError) as error:
        Email(f"a{local}@{domain}")
    assert error.value.code == "shared.invalid_email"
