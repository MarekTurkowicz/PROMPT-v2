from typing import Protocol

from app.access.core.domain.entities.user import User
from app.administration.core.ports.api.commands.set_user_active_command import SetUserActiveCommand
from app.shared.core.ports.api.actor import Actor


class SetUserActivePort(Protocol):
    def execute(self, actor: Actor, command: SetUserActiveCommand) -> User: ...
