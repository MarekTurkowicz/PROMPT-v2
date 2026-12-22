from dataclasses import replace

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.ports.spi.db.repositories.group_access_port import GroupAccessPort
from app.organization.core.application.group_parent import ensure_valid_parent
from app.organization.core.domain.entities.member_group import MemberGroup
from app.organization.core.domain.exceptions import GroupNameDuplicationError, GroupNotFoundError
from app.organization.core.ports.api.commands.update_group_command import UpdateGroupCommand
from app.organization.core.ports.api.update_group_port import UpdateGroupPort
from app.organization.core.ports.spi.db.repositories.member_group_port import MemberGroupPort
from app.shared.core.ports.api.actor import Actor
from app.shared.core.utils import is_not_unset


class UpdateGroupUseCase(UpdateGroupPort):
    def __init__(
        self, group_repository: MemberGroupPort, group_access: GroupAccessPort, authorizer: Authorizer
    ) -> None:
        self._group_repository = group_repository
        self._group_access = group_access
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.UPDATE_GROUP)
    def execute(self, actor: Actor, command: UpdateGroupCommand) -> MemberGroup:
        group = self._group_repository.get_by_id(command.organization_id, command.group_id)
        if group is None:
            raise GroupNotFoundError(command.group_id)
        updated = replace(
            group,
            name=command.name if is_not_unset(command.name) else group.name,
            description=command.description if is_not_unset(command.description) else group.description,
            parent_id=command.parent_id if is_not_unset(command.parent_id) else group.parent_id,
        )
        if updated.parent_id != group.parent_id:
            ensure_valid_parent(self._group_repository, command.organization_id, updated.parent_id, group.id)
            if updated.parent_id is not None:
                # Members of a subgroup inherit the roles of its parents, so a move is a role grant.
                organization_id = command.organization_id
                inherited = self._group_access.get_group_permissions(organization_id, updated.parent_id)
                self._authorizer.authorize_grant(actor, organization_id, inherited)
        if updated.name != group.name and self._group_repository.exists_by_name(
            command.organization_id, updated.name, exclude_group_id=group.id
        ):
            raise GroupNameDuplicationError(updated.name)
        changed = frozenset(
            field
            for field in ("name", "description", "parent_id")
            if getattr(updated, field) != getattr(group, field)
        )
        if not changed:
            return group
        return self._group_repository.update_obj(updated, changed)
