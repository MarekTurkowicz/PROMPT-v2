from typing import Protocol

from app.finance.core.domain.entities.funding import Funding
from app.finance.core.ports.api.queries.get_funding_query import GetFundingQuery
from app.shared.core.ports.api.actor import Actor


class GetFundingPort(Protocol):
    def execute(self, actor: Actor, query: GetFundingQuery) -> Funding: ...
