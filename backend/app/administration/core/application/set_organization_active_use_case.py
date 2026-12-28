from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_staff
from app.administration.core.ports.api.commands.set_organization_active_command import (
    SetOrganizationActiveCommand,
)
from app.administration.core.ports.api.set_organization_active_port import (
    SetOrganizationActivePort,
)
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.ports.spi.db.repositories.organization_port import OrganizationPort
from app.shared.core.ports.api.actor import Actor


class SetOrganizationActiveUseCase(SetOrganizationActivePort):
    def __init__(self, repository: OrganizationPort, authorizer: Authorizer) -> None:
        self._repository = repository
        self._authorizer = authorizer

    @requires_staff
    def execute(self, actor: Actor, command: SetOrganizationActiveCommand) -> Organization:
        organization = self._repository.set_active(command.organization_id, command.is_active)
        if organization is None:
            raise OrganizationNotFoundError(command.organization_id)
        return organization
