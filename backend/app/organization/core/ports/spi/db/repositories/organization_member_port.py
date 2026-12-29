from typing import Protocol

from app.organization.core.domain.entities.organization_member import (
    OrganizationMember,
)
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.member_list import MemberListItem
from app.shared.core.domain.entity_list_page import EntityListPage


class OrganizationMemberPort(Protocol):
    def exists(self, organization_id: int, user_id: int) -> bool: ...
    def get_by_id(self, member_id: int) -> OrganizationMember | None: ...
    def get_active_member_ids(self, organization_id: int, member_ids: frozenset[int]) -> frozenset[int]: ...
    def get_member_by_user_id(self, organization_id: int, user_id: int) -> OrganizationMember | None: ...
    def create_obj(self, member_entity: OrganizationMember) -> OrganizationMember: ...
    def get_member_page_for_organization(
        self,
        organization_id: int,
        search: str | None,
        status: MemberStatus | None,
        limit: int,
        offset: int,
    ) -> EntityListPage[MemberListItem]: ...
