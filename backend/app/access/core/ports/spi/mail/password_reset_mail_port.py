from typing import Protocol

from app.access.core.domain.entities.password_reset_token import PasswordResetToken


class PasswordResetMailPort(Protocol):
    def is_enabled(self) -> bool: ...

    def send_reset_link(self, reset_token: PasswordResetToken) -> None: ...
