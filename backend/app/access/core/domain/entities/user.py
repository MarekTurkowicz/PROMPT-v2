from dataclasses import dataclass

from app.shared.core.domain.value_objects.email import Email


@dataclass(frozen=True, slots=True)
class User:
    email: Email
