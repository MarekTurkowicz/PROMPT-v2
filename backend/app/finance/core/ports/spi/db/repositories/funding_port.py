from typing import Protocol

from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.shared.core.domain.entity_list_page import EntityListPage


class FundingPort(Protocol):
    def get_funding_page_for_organization(
        self,
        organization_id: int,
        limit: int,
        offset: int,
    ) -> EntityListPage[Funding]: ...

    def get_by_id(self, funding_id: int) -> Funding | None: ...

    def create_obj(self, funding_entity: Funding) -> Funding: ...

    def update_obj(self, funding_entity: Funding, fields: tuple[str, ...]) -> Funding: ...

    def update_many(self, funding_entities: tuple[Funding, ...], fields: tuple[str, ...]) -> None: ...

    def get_by_ids(self, funding_ids: tuple[int, ...]) -> tuple[Funding, ...]: ...

    def get_attached_funding_ids(self, funding_ids: tuple[int, ...]) -> frozenset[int]: ...

    def delete_many(self, funding_ids: tuple[int, ...]) -> None: ...

    def get_task_template_list(self, funding_id: int) -> tuple[TaskTemplate, ...]: ...
