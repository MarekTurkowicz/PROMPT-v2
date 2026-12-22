from typing import Protocol

from app.finance.core.domain.delete_fundings_result import DeleteFundingsResult
from app.finance.core.ports.api.commands.delete_fundings_command import DeleteFundingsCommand
from app.shared.core.ports.api.actor import Actor


class DeleteFundingsPort(Protocol):
    def execute(self, actor: Actor, command: DeleteFundingsCommand) -> DeleteFundingsResult: ...
