from typing import Protocol

from app.organization.core.domain.entities.member_group import MemberGroup


class MemberGroupPort(Protocol):
    def get_groups_for_organization(self, organization_id: int) -> list[MemberGroup]: ...

    def get_by_id(self, organization_id: int, group_id: int) -> MemberGroup | None: ...

    def exists_by_name(
        self, organization_id: int, name: str, exclude_group_id: int | None = None
    ) -> bool: ...

    def has_subgroups(self, group_id: int) -> bool: ...

    def create_obj(self, group: MemberGroup) -> MemberGroup: ...

    def update_obj(self, group: MemberGroup, fields: frozenset[str]) -> MemberGroup:
        """Save only the given entity fields, so a concurrent change of another field is kept."""

    def delete_by_id(self, group_id: int) -> None: ...

    def get_member_ids(self, group_id: int, among: frozenset[int] | None = None) -> frozenset[int]: ...

    def add_members(self, group_id: int, member_ids: frozenset[int]) -> frozenset[int]:
        """Return the ids this call added; members already in the group are left out."""

    def remove_members(self, group_id: int, member_ids: frozenset[int]) -> frozenset[int]:
        """Return the ids this call removed; ids not in the group are left out."""
