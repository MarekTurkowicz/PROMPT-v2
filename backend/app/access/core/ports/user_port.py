from typing import Protocol

from app.shared.core.domain.value_objects.email import Email


class UserPort(Protocol):
    def get_id_by_email(self, email: Email) -> int | None: ...
