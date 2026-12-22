from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.ports.api.get_organization_funding_list_port import (
    GetOrganizationFundingListPort,
)
from app.finance.core.ports.api.queries.get_organization_funding_list_query import (
    GetOrganizationFundingListQuery,
)
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetOrganizationFundingListUseCase(GetOrganizationFundingListPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        funding_repository: FundingPort,
        authorizer: Authorizer,
    ) -> None:
        self._organization_repository = organization_repository
        self._funding_repository = funding_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.GET_FUNDING_LIST)
    def execute(self, actor: Actor, query: GetOrganizationFundingListQuery) -> EntityListPage[Funding]:
        if self._organization_repository.get_by_id(query.organization_id) is None:
            raise OrganizationNotFoundError(query.organization_id)

        return self._funding_repository.get_funding_page_for_organization(
            organization_id=query.organization_id,
            limit=query.limit,
            offset=query.offset,
        )
