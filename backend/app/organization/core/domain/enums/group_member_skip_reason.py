from enum import StrEnum


class GroupMemberSkipReason(StrEnum):
    MEMBER_NOT_FOUND = "member_not_found"
    INACTIVE_MEMBER = "inactive_member"
    ALREADY_IN_GROUP = "already_in_group"
    NOT_IN_GROUP = "not_in_group"
