from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.exceptions import GroupHasSubgroupsError, GroupNotFoundError
from app.organization.core.ports.api.commands.delete_group_command import DeleteGroupCommand
from app.organization.core.ports.api.delete_group_port import DeleteGroupPort
from app.organization.core.ports.spi.db.repositories.member_group_port import MemberGroupPort
from app.shared.core.ports.api.actor import Actor


class DeleteGroupUseCase(DeleteGroupPort):
    def __init__(self, group_repository: MemberGroupPort, authorizer: Authorizer) -> None:
        self._group_repository = group_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.DELETE_GROUP)
    def execute(self, actor: Actor, command: DeleteGroupCommand) -> None:
        if self._group_repository.get_by_id(command.organization_id, command.group_id) is None:
            raise GroupNotFoundError(command.group_id)
        if self._group_repository.has_subgroups(command.group_id):
            raise GroupHasSubgroupsError(command.group_id)
        self._group_repository.delete_by_id(command.group_id)
