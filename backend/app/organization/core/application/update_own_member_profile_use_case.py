from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.application.member_profile import apply_profile_changes, get_changed_fields
from app.organization.core.domain.exceptions import MemberNotFoundError
from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.commands.update_own_member_profile_command import (
    UpdateOwnMemberProfileCommand,
)
from app.organization.core.ports.api.update_own_member_profile_port import (
    UpdateOwnMemberProfilePort,
)
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class UpdateOwnMemberProfileUseCase(UpdateOwnMemberProfilePort):
    def __init__(self, member_repository: OrganizationMemberPort, authorizer: Authorizer) -> None:
        self._member_repository = member_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.UPDATE_OWN_MEMBER_PROFILE)
    def execute(self, actor: Actor, command: UpdateOwnMemberProfileCommand) -> MemberListItem:
        member = self._member_repository.get_member_by_user_id(command.organization_id, actor.user_id)
        if member is None or member.id is None:
            raise MemberNotFoundError(None)
        self._member_repository.update_profile(
            apply_profile_changes(member, command.changes), get_changed_fields(command.changes)
        )
        updated = self._member_repository.get_member_item(command.organization_id, member.id)
        if updated is None:
            raise MemberNotFoundError(member.id)
        return updated
