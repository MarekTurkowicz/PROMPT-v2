from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.application.group_parent import ensure_valid_parent
from app.organization.core.domain.entities.member_group import MemberGroup
from app.organization.core.domain.exceptions import GroupNameDuplicationError, OrganizationNotFoundError
from app.organization.core.ports.api.commands.create_group_command import CreateGroupCommand
from app.organization.core.ports.api.create_group_port import CreateGroupPort
from app.organization.core.ports.spi.db.repositories.member_group_port import MemberGroupPort
from app.organization.core.ports.spi.db.repositories.organization_port import OrganizationPort
from app.shared.core.ports.api.actor import Actor


class CreateGroupUseCase(CreateGroupPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        group_repository: MemberGroupPort,
        authorizer: Authorizer,
    ) -> None:
        self._organization_repository = organization_repository
        self._group_repository = group_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.CREATE_GROUP)
    def execute(self, actor: Actor, command: CreateGroupCommand) -> MemberGroup:
        if self._organization_repository.get_by_id(command.organization_id) is None:
            raise OrganizationNotFoundError(command.organization_id)
        group = MemberGroup(
            id=None,
            organization_id=command.organization_id,
            name=command.name,
            description=command.description,
            parent_id=command.parent_id,
        )
        ensure_valid_parent(self._group_repository, command.organization_id, command.parent_id)
        if self._group_repository.exists_by_name(command.organization_id, group.name):
            raise GroupNameDuplicationError(group.name)
        return self._group_repository.create_obj(group)
