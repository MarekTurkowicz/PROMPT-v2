from dataclasses import fields, replace

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.exceptions import FundingNotFoundError
from app.finance.core.ports.api.commands.update_funding_command import UpdateFundingCommand
from app.finance.core.ports.api.update_funding_port import UpdateFundingPort
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.shared.core.ports.api.actor import Actor
from app.shared.core.ports.api.unset import UNSET

_KEY_FIELDS = {"organization_id", "funding_id"}


class UpdateFundingUseCase(UpdateFundingPort):
    def __init__(self, funding_repository: FundingPort, authorizer: Authorizer) -> None:
        self._funding_repository = funding_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.UPDATE_FUNDING)
    def execute(self, actor: Actor, command: UpdateFundingCommand) -> Funding:
        funding = self._funding_repository.get_by_id(command.funding_id)
        if funding is None or funding.organization_id != command.organization_id:
            raise FundingNotFoundError(command.funding_id)

        changes = {
            field.name: getattr(command, field.name)
            for field in fields(command)
            if field.name not in _KEY_FIELDS and getattr(command, field.name) is not UNSET
        }
        # replace() builds a new entity, so its rules check the merged values, e.g. new end vs old start.
        updated = replace(funding, **changes)
        return self._funding_repository.update_obj(updated, tuple(changes))
