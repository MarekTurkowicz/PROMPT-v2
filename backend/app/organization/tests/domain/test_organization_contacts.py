import pytest

from app.organization.core.domain.constants import CONTACT_NAME_MAX_LENGTH, MEMBER_PHONE_MAX_LENGTH
from app.organization.core.domain.exceptions import InvalidContactPersonError
from app.organization.core.domain.value_objects.organization_contacts import ContactPerson


def test_contact_email_is_normalized() -> None:
    assert ContactPerson(email=" Jan.Nowak@Acme.PL ").email == "jan.nowak@acme.pl"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", "a" * (CONTACT_NAME_MAX_LENGTH + 1)),
        ("email", "a" * 250 + "@acme.pl"),
        ("phone", "1" * (MEMBER_PHONE_MAX_LENGTH + 1)),
    ],
)
def test_too_long_contact_field_is_rejected(field: str, value: str) -> None:
    with pytest.raises(InvalidContactPersonError) as error:
        ContactPerson(**{field: value})
    assert error.value.params["field"] == field
