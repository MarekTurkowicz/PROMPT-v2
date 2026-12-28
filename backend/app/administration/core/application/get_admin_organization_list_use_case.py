from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_staff
from app.administration.core.ports.api.get_admin_organization_list_port import (
    GetAdminOrganizationListPort,
)
from app.administration.core.ports.api.queries.get_admin_list_query import GetAdminListQuery
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.ports.spi.db.repositories.organization_port import OrganizationPort
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetAdminOrganizationListUseCase(GetAdminOrganizationListPort):
    def __init__(self, repository: OrganizationPort, authorizer: Authorizer) -> None:
        self._repository = repository
        self._authorizer = authorizer

    @requires_staff
    def execute(self, actor: Actor, query: GetAdminListQuery) -> EntityListPage[Organization]:
        return self._repository.get_list(limit=query.limit, offset=query.offset)
