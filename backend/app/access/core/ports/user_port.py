from typing import Protocol


class UserPort(Protocol):
    def get_id_by_email(self, email: str) -> int | None: ...
