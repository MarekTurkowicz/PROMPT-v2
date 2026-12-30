from dataclasses import replace

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.exceptions import (
    OrganizationNotFoundError,
    TaxIdDuplicationError,
)
from app.organization.core.domain.value_objects.organization_tax_id import (
    OrganizationTaxId,
)
from app.organization.core.ports.api.commands.update_organization_command import (
    UpdateOrganizationCommand,
)
from app.organization.core.ports.api.update_organization_port import UpdateOrganizationPort
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.shared.core.ports.api.actor import Actor
from app.shared.core.utils import is_not_unset


class UpdateOrganizationUseCase(UpdateOrganizationPort):
    def __init__(self, repository: OrganizationPort, authorizer: Authorizer) -> None:
        self._repository = repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.UPDATE_ORGANIZATION)
    def execute(self, actor: Actor, command: UpdateOrganizationCommand) -> Organization:
        organization = self._repository.get_by_id(command.organization_id)
        if organization is None:
            raise OrganizationNotFoundError(command.organization_id)

        tax_id = organization.tax_id
        if is_not_unset(command.tax_id):
            tax_id = None if command.tax_id is None else OrganizationTaxId(command.tax_id)
            if (
                tax_id is not None
                and tax_id != organization.tax_id
                and self._repository.exists_by_tax_id(tax_id.value)
            ):
                raise TaxIdDuplicationError(tax_id.value)

        updated = replace(
            organization,
            name=command.name if is_not_unset(command.name) else organization.name,
            tax_id=tax_id,
        )
        changed = {"name": command.name, "tax_id": command.tax_id}
        fields = frozenset(field for field, value in changed.items() if is_not_unset(value))
        return self._repository.update_obj(updated, fields)
