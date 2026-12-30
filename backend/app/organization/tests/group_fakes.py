from dataclasses import replace

from app.organization.core.domain.entities.member_group import MemberGroup


class MemberGroupRepositoryFake:
    def __init__(
        self, groups: list[MemberGroup] | None = None, memberships: dict[int, set[int]] | None = None
    ) -> None:
        self.groups: dict[int, MemberGroup] = {
            group.id: group for group in groups or [] if group.id is not None
        }
        self.deleted: list[int] = []
        self.updated_fields: list[frozenset[str]] = []
        self.memberships = memberships or {}
        self.added: list[frozenset[int]] = []
        self.added_elsewhere: set[int] = set()

    def get_groups_for_organization(self, organization_id: int) -> list[MemberGroup]:
        groups = [g for g in self.groups.values() if g.organization_id == organization_id]
        return sorted(groups, key=lambda g: (g.name, g.id or 0))

    def get_by_id(self, organization_id: int, group_id: int) -> MemberGroup | None:
        group = self.groups.get(group_id)
        return group if group is not None and group.organization_id == organization_id else None

    def exists_by_name(self, organization_id: int, name: str, exclude_group_id: int | None = None) -> bool:
        return any(
            g.organization_id == organization_id and g.name == name and g.id != exclude_group_id
            for g in self.groups.values()
        )

    def has_subgroups(self, group_id: int) -> bool:
        return any(g.parent_id == group_id for g in self.groups.values())

    def create_obj(self, group: MemberGroup) -> MemberGroup:
        group_id = max(self.groups, default=0) + 1
        created = replace(group, id=group_id)
        self.groups[group_id] = created
        return created

    def update_obj(self, group: MemberGroup, fields: frozenset[str]) -> MemberGroup:
        self.updated_fields.append(fields)
        if group.id is not None:
            self.groups[group.id] = group
        return group

    def delete_by_id(self, group_id: int) -> None:
        self.deleted.append(group_id)
        self.groups.pop(group_id, None)

    def get_member_ids(self, group_id: int, among: frozenset[int] | None = None) -> frozenset[int]:
        member_ids = frozenset(self.memberships.get(group_id, set()))
        return member_ids if among is None else member_ids & among

    def add_members(self, group_id: int, member_ids: frozenset[int]) -> frozenset[int]:
        current = self.memberships.setdefault(group_id, set())
        inserted = frozenset(member_ids - current - self.added_elsewhere)
        self.added.append(member_ids)
        current.update(member_ids)
        return inserted

    def remove_members(self, group_id: int, member_ids: frozenset[int]) -> frozenset[int]:
        current = self.memberships.setdefault(group_id, set())
        removed = frozenset(member_ids & current)
        current.difference_update(member_ids)
        return removed
