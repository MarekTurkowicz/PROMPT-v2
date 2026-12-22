from typing import Protocol

from app.organization.core.ports.api.commands.delete_group_command import DeleteGroupCommand
from app.shared.core.ports.api.actor import Actor


class DeleteGroupPort(Protocol):
    def execute(self, actor: Actor, command: DeleteGroupCommand) -> None: ...
