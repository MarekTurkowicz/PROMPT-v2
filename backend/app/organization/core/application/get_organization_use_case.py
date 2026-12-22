from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.ports.api.get_organization_port import GetOrganizationPort
from app.organization.core.ports.api.queries.get_organization_query import GetOrganizationQuery
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.shared.core.ports.api.actor import Actor


class GetOrganizationUseCase(GetOrganizationPort):
    def __init__(self, repository: OrganizationPort, authorizer: Authorizer) -> None:
        self._repository = repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.GET_ORGANIZATION)
    def execute(self, actor: Actor, query: GetOrganizationQuery) -> Organization:
        organization = self._repository.get_by_id(query.organization_id)
        if organization is None:
            raise OrganizationNotFoundError(query.organization_id)
        return organization
