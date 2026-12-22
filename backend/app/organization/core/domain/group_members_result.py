from dataclasses import dataclass

from app.organization.core.domain.enums.group_member_skip_reason import GroupMemberSkipReason


@dataclass(frozen=True, slots=True)
class SkippedGroupMember:
    member_id: int
    reason: GroupMemberSkipReason


@dataclass(frozen=True, slots=True)
class AddGroupMembersResult:
    added_member_ids: tuple[int, ...]
    skipped: tuple[SkippedGroupMember, ...]


@dataclass(frozen=True, slots=True)
class RemoveGroupMembersResult:
    removed_member_ids: tuple[int, ...]
    skipped: tuple[SkippedGroupMember, ...]
