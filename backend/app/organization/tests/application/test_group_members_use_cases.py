import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError, PermissionEscalationError
from app.organization.core.application.add_members_to_group_use_case import AddMembersToGroupUseCase
from app.organization.core.application.remove_members_from_group_use_case import (
    RemoveMembersFromGroupUseCase,
)
from app.organization.core.domain.entities.member_group import MemberGroup
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.group_member_skip_reason import GroupMemberSkipReason
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.exceptions import GroupNotFoundError
from app.organization.core.domain.group_members_result import AddGroupMembersResult, SkippedGroupMember
from app.organization.core.ports.api.commands.add_members_to_group_command import (
    AddMembersToGroupCommand,
)
from app.organization.core.ports.api.commands.remove_members_from_group_command import (
    RemoveMembersFromGroupCommand,
)
from app.organization.tests.group_fakes import MemberGroupRepositoryFake
from app.shared.core.ports.api.actor import Actor

ACTOR = Actor(user_id=1, is_superuser=False)
ALL = frozenset({PermissionEnum.ADD_GROUP_MEMBER, PermissionEnum.REMOVE_GROUP_MEMBER})
GROUP_PERMISSIONS = frozenset({PermissionEnum.GET_GROUP_LIST})


class MemberRepositoryFake:
    def __init__(self, members: list[OrganizationMember]) -> None:
        self.members = members

    def exists(self, organization_id: int, user_id: int) -> bool:
        raise AssertionError

    def get_by_id(self, member_id: int) -> OrganizationMember | None:
        raise AssertionError

    def create_obj(self, member_entity: OrganizationMember) -> OrganizationMember:
        raise AssertionError

    def get_by_ids(self, organization_id: int, member_ids: frozenset[int]) -> list[OrganizationMember]:
        return [m for m in self.members if m.organization_id == organization_id and m.id in member_ids]


class AccessRepositoryFake:
    def __init__(self, permissions: frozenset[PermissionEnum]) -> None:
        self.permissions = permissions

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess:
        return OrganizationAccess(is_active_member=True, permissions=self.permissions)


class GroupAccessFake:
    def get_group_permissions(self, organization_id: int, group_id: int) -> frozenset[PermissionEnum]:
        return GROUP_PERMISSIONS


def _member(member_id: int, status: MemberStatus, organization_id: int = 4) -> OrganizationMember:
    return OrganizationMember(id=member_id, user_id=member_id, organization_id=organization_id, status=status)


MEMBERS = [
    _member(11, MemberStatus.ACTIVE),
    _member(12, MemberStatus.INVITED),
    _member(13, MemberStatus.SUSPENDED),
    _member(14, MemberStatus.LEFT),
    _member(15, MemberStatus.ACTIVE),
    _member(16, MemberStatus.ACTIVE, organization_id=9),
]


def _groups() -> MemberGroupRepositoryFake:
    return MemberGroupRepositoryFake(
        [
            MemberGroup(id=2, organization_id=4, name="Zespół"),
            MemberGroup(id=5, organization_id=9, name="Obca"),
        ],
        memberships={2: {15}},
    )


def _add(
    member_ids: tuple[int, ...],
    permissions: frozenset[PermissionEnum] = ALL | GROUP_PERMISSIONS,
    group_id: int = 2,
) -> tuple[AddGroupMembersResult, MemberGroupRepositoryFake]:
    groups = _groups()
    use_case = AddMembersToGroupUseCase(
        groups,
        MemberRepositoryFake(MEMBERS),
        GroupAccessFake(),
        Authorizer(AccessRepositoryFake(permissions)),
    )
    return use_case.execute(ACTOR, AddMembersToGroupCommand(4, group_id, member_ids)), groups


def test_adds_the_valid_members_and_reports_the_skipped_ones() -> None:
    result, groups = _add((11, 12, 13, 14, 15, 16, 99, 11))
    assert result.added_member_ids == (11, 12)
    assert result.skipped == (
        SkippedGroupMember(13, GroupMemberSkipReason.INACTIVE_MEMBER),
        SkippedGroupMember(14, GroupMemberSkipReason.INACTIVE_MEMBER),
        SkippedGroupMember(15, GroupMemberSkipReason.ALREADY_IN_GROUP),
        SkippedGroupMember(16, GroupMemberSkipReason.MEMBER_NOT_FOUND),
        SkippedGroupMember(99, GroupMemberSkipReason.MEMBER_NOT_FOUND),
    )
    assert groups.added == [frozenset({11, 12})]


def test_nothing_to_add_writes_nothing_and_skips_the_grant_check() -> None:
    result, groups = _add((13, 15), permissions=ALL)
    assert result.added_member_ids == ()
    assert groups.added == []


def test_adding_members_needs_the_group_permissions() -> None:
    with pytest.raises(PermissionEscalationError):
        _add((11,), permissions=ALL)


def test_adding_to_a_group_of_another_organization_is_not_found() -> None:
    with pytest.raises(GroupNotFoundError):
        _add((11,), group_id=5)


def test_adding_without_permission_denies_access() -> None:
    with pytest.raises(AccessDeniedError):
        _add((11,), permissions=GROUP_PERMISSIONS)


def test_removes_the_given_members_and_reports_the_others() -> None:
    groups = _groups()
    use_case = RemoveMembersFromGroupUseCase(groups, Authorizer(AccessRepositoryFake(ALL)))
    result = use_case.execute(ACTOR, RemoveMembersFromGroupCommand(4, 2, (15, 99, 15)))
    assert result.removed_member_ids == (15,)
    assert result.skipped == (SkippedGroupMember(99, GroupMemberSkipReason.NOT_IN_GROUP),)
    assert groups.get_member_ids(2) == frozenset()


def test_a_member_added_by_a_concurrent_request_is_reported_as_already_in_group() -> None:
    groups = _groups()
    groups.added_elsewhere = {12}
    use_case = AddMembersToGroupUseCase(
        groups,
        MemberRepositoryFake(MEMBERS),
        GroupAccessFake(),
        Authorizer(AccessRepositoryFake(ALL | GROUP_PERMISSIONS)),
    )
    result = use_case.execute(ACTOR, AddMembersToGroupCommand(4, 2, (11, 12)))
    assert result.added_member_ids == (11,)
    assert result.skipped == (SkippedGroupMember(12, GroupMemberSkipReason.ALREADY_IN_GROUP),)


def test_removing_from_a_missing_group_is_not_found() -> None:
    use_case = RemoveMembersFromGroupUseCase(_groups(), Authorizer(AccessRepositoryFake(ALL)))
    with pytest.raises(GroupNotFoundError):
        use_case.execute(ACTOR, RemoveMembersFromGroupCommand(4, 5, (15,)))
