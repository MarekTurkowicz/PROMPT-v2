from typing import Protocol

from app.finance.core.domain.funding_bulk_results import UpdateFundingsResult
from app.finance.core.ports.api.commands.update_fundings_command import UpdateFundingsCommand
from app.shared.core.ports.api.actor import Actor


class UpdateFundingsPort(Protocol):
    def execute(self, actor: Actor, command: UpdateFundingsCommand) -> UpdateFundingsResult: ...
