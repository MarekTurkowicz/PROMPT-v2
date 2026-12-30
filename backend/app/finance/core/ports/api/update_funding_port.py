from typing import Protocol

from app.finance.core.domain.entities.funding import Funding
from app.finance.core.ports.api.commands.update_funding_command import UpdateFundingCommand
from app.shared.core.ports.api.actor import Actor


class UpdateFundingPort(Protocol):
    def execute(self, actor: Actor, command: UpdateFundingCommand) -> Funding: ...
