from typing import Protocol

from app.finance.core.domain.entities.funding import Funding
from app.finance.core.ports.api.queries.get_organization_funding_list_query import (
    GetOrganizationFundingListQuery,
)
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetOrganizationFundingListPort(Protocol):
    def execute(self, actor: Actor, query: GetOrganizationFundingListQuery) -> EntityListPage[Funding]: ...
