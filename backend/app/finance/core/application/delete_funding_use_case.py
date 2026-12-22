from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.domain.exceptions import FundingNotFoundError
from app.finance.core.ports.api.commands.delete_funding_command import DeleteFundingCommand
from app.finance.core.ports.api.delete_funding_port import DeleteFundingPort
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.shared.core.ports.api.actor import Actor


class DeleteFundingUseCase(DeleteFundingPort):
    def __init__(self, funding_repository: FundingPort, authorizer: Authorizer) -> None:
        self._funding_repository = funding_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.DELETE_FUNDING)
    def execute(self, actor: Actor, command: DeleteFundingCommand) -> None:
        funding = self._funding_repository.get_by_id(command.funding_id)
        if funding is None or funding.organization_id != command.organization_id:
            raise FundingNotFoundError(command.funding_id)

        self._funding_repository.delete_obj(command.funding_id)
