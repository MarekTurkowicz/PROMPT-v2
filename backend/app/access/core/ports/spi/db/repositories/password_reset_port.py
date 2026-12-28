from typing import Protocol

from app.access.core.domain.entities.password_reset_token import PasswordResetToken


class PasswordResetPort(Protocol):
    def create_reset_token(self, email: str) -> PasswordResetToken | None:
        """Returns None when there is no active account with this email."""
        ...

    def reset_password(self, uid: str, token: str, new_password: str) -> None:
        """Raises InvalidPasswordResetTokenError or WeakPasswordError."""
        ...
