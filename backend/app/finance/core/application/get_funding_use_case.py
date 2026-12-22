from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.application.funding_lookup import get_organization_funding
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.ports.api.get_funding_port import GetFundingPort
from app.finance.core.ports.api.queries.get_funding_query import GetFundingQuery
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.shared.core.ports.api.actor import Actor


class GetFundingUseCase(GetFundingPort):
    def __init__(self, funding_repository: FundingPort, authorizer: Authorizer) -> None:
        self._funding_repository = funding_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.GET_FUNDING)
    def execute(self, actor: Actor, query: GetFundingQuery) -> Funding:
        return get_organization_funding(self._funding_repository, query.organization_id, query.funding_id)
