from typing import Protocol

from app.organization.core.domain.entities.organization import Organization
from app.organization.core.ports.api.queries.get_organization_query import GetOrganizationQuery
from app.shared.core.ports.api.actor import Actor


class GetOrganizationPort(Protocol):
    def execute(self, actor: Actor, query: GetOrganizationQuery) -> Organization: ...
