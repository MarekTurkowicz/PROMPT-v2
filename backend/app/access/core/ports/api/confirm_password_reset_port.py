from typing import Protocol

from app.access.core.ports.api.commands.confirm_password_reset_command import (
    ConfirmPasswordResetCommand,
)


class ConfirmPasswordResetPort(Protocol):
    def execute(self, command: ConfirmPasswordResetCommand) -> None: ...
