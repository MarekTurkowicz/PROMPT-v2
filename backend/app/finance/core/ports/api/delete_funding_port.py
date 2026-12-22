from typing import Protocol

from app.finance.core.ports.api.commands.delete_funding_command import DeleteFundingCommand
from app.shared.core.ports.api.actor import Actor


class DeleteFundingPort(Protocol):
    def execute(self, actor: Actor, command: DeleteFundingCommand) -> None: ...
