from typing import Protocol

from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.queries.get_organization_member_list_query import (
    GetOrganizationMemberListQuery,
)
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetOrganizationMemberListPort(Protocol):
    def execute(
        self, actor: Actor, query: GetOrganizationMemberListQuery
    ) -> EntityListPage[MemberListItem]: ...
