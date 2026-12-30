from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.enums.group_member_skip_reason import GroupMemberSkipReason
from app.organization.core.domain.exceptions import GroupNotFoundError
from app.organization.core.domain.group_members_result import RemoveGroupMembersResult, SkippedGroupMember
from app.organization.core.ports.api.commands.remove_members_from_group_command import (
    RemoveMembersFromGroupCommand,
)
from app.organization.core.ports.api.remove_members_from_group_port import (
    RemoveMembersFromGroupPort,
)
from app.organization.core.ports.spi.db.repositories.member_group_port import MemberGroupPort
from app.shared.core.ports.api.actor import Actor


class RemoveMembersFromGroupUseCase(RemoveMembersFromGroupPort):
    def __init__(self, group_repository: MemberGroupPort, authorizer: Authorizer) -> None:
        self._group_repository = group_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.REMOVE_GROUP_MEMBER)
    def execute(self, actor: Actor, command: RemoveMembersFromGroupCommand) -> RemoveGroupMembersResult:
        if self._group_repository.get_by_id(command.organization_id, command.group_id) is None:
            raise GroupNotFoundError(command.group_id)
        requested = tuple(dict.fromkeys(command.member_ids))
        removed = self._group_repository.remove_members(command.group_id, frozenset(requested))
        return RemoveGroupMembersResult(
            removed_member_ids=tuple(member_id for member_id in requested if member_id in removed),
            skipped=tuple(
                SkippedGroupMember(member_id, GroupMemberSkipReason.NOT_IN_GROUP)
                for member_id in requested
                if member_id not in removed
            ),
        )
