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
    """Public: the reset token is the proof of identity."""

    def __init__(self, repository: PasswordResetPort) -> None:
        self._repository = repository

    def execute(self, command: ConfirmPasswordResetCommand) -> None:
        self._repository.reset_password(command.uid, command.token, command.new_password)
