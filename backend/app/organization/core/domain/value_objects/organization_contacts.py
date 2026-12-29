from dataclasses import dataclass

from app.access.core.domain.constants import EMAIL_MAX_LENGTH
from app.access.core.domain.value_objects.email import Email
from app.organization.core.domain.constants import (
    CONTACT_NAME_MAX_LENGTH,
    MEMBER_PHONE_MAX_LENGTH,
)
from app.organization.core.domain.exceptions import InvalidContactPersonError


@dataclass(frozen=True, slots=True)
class ContactPerson:
    name: str | None = None
    email: str | None = None
    phone: str | None = None

    def __post_init__(self) -> None:
        if self.email is not None:
            object.__setattr__(self, "email", Email(self.email.strip()).value)
        for field_name, max_length in (
            ("name", CONTACT_NAME_MAX_LENGTH),
            ("email", EMAIL_MAX_LENGTH),
            ("phone", MEMBER_PHONE_MAX_LENGTH),
        ):
            value = getattr(self, field_name)
            if value is not None and len(value) > max_length:
                raise InvalidContactPersonError(field_name, f"must be at most {max_length} characters.")


@dataclass(frozen=True, slots=True)
class OrganizationContacts:
    main: ContactPerson | None = None
    billing: ContactPerson | None = None
    technical: ContactPerson | None = None
