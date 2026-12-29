import logging

from app.access.core.application.without_permission import without_permission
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
from app.access.core.ports.user_port import UserPort

logger = logging.getLogger(__name__)


class RequestPasswordResetUseCase(RequestPasswordResetPort):
    def __init__(
        self,
        user_repository: UserPort,
        repository: PasswordResetPort,
        mail: PasswordResetMailPort,
    ) -> None:
        self._user_repository = user_repository
        self._repository = repository
        self._mail = mail

    @without_permission("The caller is not logged in and must not learn whether the account exists.")
    def execute(self, command: RequestPasswordResetCommand) -> None:
        if not self._mail.is_enabled():
            logger.warning("Password reset requested, but e-mail is disabled (EMAIL_ENABLED).")
            return
        user_id = self._user_repository.get_id_by_email(command.email)
        if user_id is None:
            return
        reset_token = self._repository.create_reset_token(user_id)
        if reset_token is not None:
            self._mail.send_reset_link(reset_token)
