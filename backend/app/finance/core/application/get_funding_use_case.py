from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.exceptions import FundingNotFoundError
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
        funding = self._funding_repository.get_by_id(query.funding_id)
        # A funding of another organization answers 404 too, so its existence is not revealed.
        if funding is None or funding.organization_id != query.organization_id:
            raise FundingNotFoundError(query.funding_id)
        return funding
