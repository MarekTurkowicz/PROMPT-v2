from typing import Protocol

from app.finance.core.domain.entities.funding import Funding
from app.finance.core.ports.api.commands.create_funding_command import CreateFundingCommand
from app.shared.core.ports.api.actor import Actor


class CreateFundingPort(Protocol):
    def execute(self, actor: Actor, command: CreateFundingCommand) -> Funding: ...
