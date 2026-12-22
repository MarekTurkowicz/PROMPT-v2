from typing import Protocol

from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.queries.get_own_member_profile_query import GetOwnMemberProfileQuery
from app.shared.core.ports.api.actor import Actor


class GetOwnMemberProfilePort(Protocol):
    def execute(self, actor: Actor, query: GetOwnMemberProfileQuery) -> MemberListItem: ...
