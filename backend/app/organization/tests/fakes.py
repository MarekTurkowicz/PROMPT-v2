from collections.abc import Iterable
from dataclasses import replace

from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.member_list import MemberListItem
from app.shared.core.domain.entity_list_page import EntityListPage


class OrganizationMemberRepositoryFake:
    def __init__(
        self,
        members: Iterable[OrganizationMember] = (),
        list_items: Iterable[MemberListItem] = (),
    ) -> None:
        self.members = list(members)
        self.list_items = list(list_items)
        self.page_calls: list[tuple[int, str | None, MemberStatus | None, int, int]] = []

    def exists(self, organization_id: int, user_id: int) -> bool:
        return any(m.organization_id == organization_id and m.user_id == user_id for m in self.members)

    def get_by_id(self, member_id: int) -> OrganizationMember | None:
        return next((m for m in self.members if m.id == member_id), None)

    def create_obj(self, member_entity: OrganizationMember) -> OrganizationMember:
        created = replace(member_entity, id=len(self.members) + 1)
        self.members.append(created)
        return created

    def get_member_page_for_organization(
        self,
        organization_id: int,
        search: str | None,
        status: MemberStatus | None,
        limit: int,
        offset: int,
    ) -> EntityListPage[MemberListItem]:
        self.page_calls.append((organization_id, search, status, limit, offset))
        items = [item for item in self.list_items if item.member.organization_id == organization_id]
        if status is not None:
            items = [item for item in items if item.member.status is status]
        return EntityListPage(items=tuple(items[offset : offset + limit]), total=len(items))
