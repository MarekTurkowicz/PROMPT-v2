from collections.abc import Iterable
from dataclasses import replace

from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.member_list import MemberListItem
from app.shared.core.domain.entity_list_page import EntityListPage


class OrganizationRepositoryFake:
    def __init__(self, organization: Organization | None) -> None:
        self.organization = organization

    def get_all_ids(self) -> list[int]:
        raise AssertionError

    def exists_by_tax_id(self, tax_id: str) -> bool:
        raise AssertionError

    def get_by_id(self, organization_id: int) -> Organization | None:
        organization = self.organization
        if organization is None or organization.id != organization_id:
            return None
        return organization

    def create_obj(self, organization_entity: Organization) -> Organization:
        raise AssertionError

    def update_obj(self, organization_entity: Organization, fields: frozenset[str]) -> Organization:
        raise AssertionError


class AccessRepositoryFake:
    def __init__(self, access: OrganizationAccess) -> None:
        self.access = access

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess:
        return self.access


class OrganizationMemberRepositoryFake:
    def __init__(
        self,
        members: Iterable[OrganizationMember] = (),
        list_items: Iterable[MemberListItem] = (),
    ) -> None:
        self.members = list(members)
        self.list_items = list(list_items)
        self.page_calls: list[tuple[int, str | None, MemberStatus | None, int, int]] = []
        self.updated_profiles: list[OrganizationMember] = []
        self.updated_profile_fields: list[frozenset[str]] = []

    def exists(self, organization_id: int, user_id: int) -> bool:
        return any(m.organization_id == organization_id and m.user_id == user_id for m in self.members)

    def get_by_id(self, member_id: int) -> OrganizationMember | None:
        return next((m for m in self.members if m.id == member_id), None)

    def get_member_by_user_id(self, organization_id: int, user_id: int) -> OrganizationMember | None:
        members = [*self.members, *(item.member for item in self.list_items)]
        return next(
            (m for m in members if m.organization_id == organization_id and m.user_id == user_id), None
        )

    def create_obj(self, member_entity: OrganizationMember) -> OrganizationMember:
        created = replace(member_entity, id=len(self.members) + 1)
        self.members.append(created)
        return created

    def get_member_item(self, organization_id: int, member_id: int) -> MemberListItem | None:
        return next(
            (
                item
                for item in self.list_items
                if item.member.id == member_id and item.member.organization_id == organization_id
            ),
            None,
        )

    def update_profile(self, member_entity: OrganizationMember, fields: frozenset[str]) -> None:
        self.updated_profiles.append(member_entity)
        self.updated_profile_fields.append(fields)
        self.list_items = [
            replace(item, member=member_entity) if item.member.id == member_entity.id else item
            for item in self.list_items
        ]

    def get_by_ids(self, organization_id: int, member_ids: frozenset[int]) -> list[OrganizationMember]:
        return [m for m in self.members if m.organization_id == organization_id and m.id in member_ids]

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
        if search:
            items = [item for item in items if _matches(item, search.lower())]
        return EntityListPage(items=tuple(items[offset : offset + limit]), total=len(items))


def _matches(item: MemberListItem, search: str) -> bool:
    fields = (item.first_name, item.last_name, item.account_email, item.member.email, item.member.job_title)
    return all(any(word in value.lower() for value in fields if value) for word in search.split())
