from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.ports.spi.db.repositories.group_access_port import GroupAccessPort
from app.organization.core.domain.enums.group_member_skip_reason import GroupMemberSkipReason
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.exceptions import GroupNotFoundError
from app.organization.core.domain.group_members_result import AddGroupMembersResult, SkippedGroupMember
from app.organization.core.ports.api.add_members_to_group_port import AddMembersToGroupPort
from app.organization.core.ports.api.commands.add_members_to_group_command import (
    AddMembersToGroupCommand,
)
from app.organization.core.ports.spi.db.repositories.member_group_port import MemberGroupPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor

GROUP_MEMBER_STATUSES = frozenset({MemberStatus.ACTIVE, MemberStatus.INVITED})


class AddMembersToGroupUseCase(AddMembersToGroupPort):
    def __init__(
        self,
        group_repository: MemberGroupPort,
        member_repository: OrganizationMemberPort,
        group_access: GroupAccessPort,
        authorizer: Authorizer,
    ) -> None:
        self._group_repository = group_repository
        self._member_repository = member_repository
        self._group_access = group_access
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.ADD_GROUP_MEMBER)
    def execute(self, actor: Actor, command: AddMembersToGroupCommand) -> AddGroupMembersResult:
        organization_id = command.organization_id
        if self._group_repository.get_by_id(organization_id, command.group_id) is None:
            raise GroupNotFoundError(command.group_id)

        requested = tuple(dict.fromkeys(command.member_ids))
        members = {m.id: m for m in self._member_repository.get_by_ids(organization_id, frozenset(requested))}
        current = self._group_repository.get_member_ids(command.group_id, among=frozenset(requested))

        added: list[int] = []
        skipped: list[SkippedGroupMember] = []
        for member_id in requested:
            member = members.get(member_id)
            if member is None:
                skipped.append(SkippedGroupMember(member_id, GroupMemberSkipReason.MEMBER_NOT_FOUND))
            elif member.status not in GROUP_MEMBER_STATUSES:
                skipped.append(SkippedGroupMember(member_id, GroupMemberSkipReason.INACTIVE_MEMBER))
            elif member_id in current:
                skipped.append(SkippedGroupMember(member_id, GroupMemberSkipReason.ALREADY_IN_GROUP))
            else:
                added.append(member_id)

        if added:
            # Members of a group get its roles and those of its parents, so adding them is a role grant.
            inherited = self._group_access.get_group_permissions(organization_id, command.group_id)
            self._authorizer.authorize_grant(actor, organization_id, inherited)
            inserted = self._group_repository.add_members(command.group_id, frozenset(added))
            # Someone else may have added a member in the meantime; report only what this request did.
            skipped += [
                SkippedGroupMember(member_id, GroupMemberSkipReason.ALREADY_IN_GROUP)
                for member_id in added
                if member_id not in inserted
            ]
            added = [member_id for member_id in added if member_id in inserted]
        return AddGroupMembersResult(added_member_ids=tuple(added), skipped=tuple(skipped))
