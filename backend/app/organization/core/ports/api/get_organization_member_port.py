from typing import Protocol

from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.queries.get_organization_member_query import GetOrganizationMemberQuery
from app.shared.core.ports.api.actor import Actor


class GetOrganizationMemberPort(Protocol):
    def execute(self, actor: Actor, query: GetOrganizationMemberQuery) -> MemberListItem: ...
