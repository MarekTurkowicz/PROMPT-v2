from typing import Protocol

from app.finance.core.domain.entities.funding import Funding
from app.shared.core.domain.entity_list_page import EntityListPage


class FundingPort(Protocol):
    def get_funding_page_for_organization(
        self,
        organization_id: int,
        limit: int,
        offset: int,
    ) -> EntityListPage[Funding]: ...

    def create_obj(self, funding_entity: Funding) -> Funding: ...
