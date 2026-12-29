from typing import Protocol

from app.access.core.ports.api.commands.request_password_reset_command import (
    RequestPasswordResetCommand,
)


class RequestPasswordResetPort(Protocol):
    def execute(self, command: RequestPasswordResetCommand) -> None: ...
