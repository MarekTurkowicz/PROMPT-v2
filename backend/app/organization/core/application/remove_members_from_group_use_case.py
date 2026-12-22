from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.exceptions import GroupNotFoundError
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
    def execute(self, actor: Actor, command: RemoveMembersFromGroupCommand) -> None:
        if self._group_repository.get_by_id(command.organization_id, command.group_id) is None:
            raise GroupNotFoundError(command.group_id)
        self._group_repository.remove_members(command.group_id, frozenset(command.member_ids))
