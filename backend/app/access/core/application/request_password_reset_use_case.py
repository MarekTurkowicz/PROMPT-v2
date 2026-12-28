import logging

from app.access.core.ports.api.commands.request_password_reset_command import (
    RequestPasswordResetCommand,
)
from app.access.core.ports.api.request_password_reset_port import (
    RequestPasswordResetPort,
)
from app.access.core.ports.spi.db.repositories.password_reset_port import (
    PasswordResetPort,
)
from app.access.core.ports.spi.mail.password_reset_mail_port import (
    PasswordResetMailPort,
)

logger = logging.getLogger(__name__)


class RequestPasswordResetUseCase(RequestPasswordResetPort):
    """Public: the caller is not logged in and must not learn whether the account exists."""

    def __init__(self, repository: PasswordResetPort, mail: PasswordResetMailPort) -> None:
        self._repository = repository
        self._mail = mail

    def execute(self, command: RequestPasswordResetCommand) -> None:
        if not self._mail.is_enabled():
            logger.warning("Password reset requested, but e-mail is disabled (EMAIL_ENABLED).")
            return
        reset_token = self._repository.create_reset_token(command.email)
        if reset_token is not None:
            self._mail.send_reset_link(reset_token)
