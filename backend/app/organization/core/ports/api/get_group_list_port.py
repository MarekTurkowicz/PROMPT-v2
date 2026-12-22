from typing import Protocol

from app.organization.core.domain.entities.member_group import MemberGroup
from app.organization.core.ports.api.queries.get_group_list_query import GetGroupListQuery
from app.shared.core.ports.api.actor import Actor


class GetGroupListPort(Protocol):
    def execute(self, actor: Actor, query: GetGroupListQuery) -> list[MemberGroup]: ...
