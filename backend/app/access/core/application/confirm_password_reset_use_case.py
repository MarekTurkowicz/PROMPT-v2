from app.access.core.application.without_permission import without_permission
from app.access.core.ports.api.commands.confirm_password_reset_command import (
    ConfirmPasswordResetCommand,
)
from app.access.core.ports.api.confirm_password_reset_port import (
    ConfirmPasswordResetPort,
)
from app.access.core.ports.spi.db.repositories.password_reset_port import (
    PasswordResetPort,
)


class ConfirmPasswordResetUseCase(ConfirmPasswordResetPort):
    def __init__(self, repository: PasswordResetPort) -> None:
        self._repository = repository

    @without_permission("The caller is not logged in; the reset token is the proof of identity.")
    def execute(self, command: ConfirmPasswordResetCommand) -> None:
        self._repository.reset_password(command.uid, command.token, command.new_password)
