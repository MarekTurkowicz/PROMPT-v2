from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.exceptions import MemberNotFoundError
from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.get_own_member_profile_port import GetOwnMemberProfilePort
from app.organization.core.ports.api.queries.get_own_member_profile_query import GetOwnMemberProfileQuery
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class GetOwnMemberProfileUseCase(GetOwnMemberProfilePort):
    def __init__(self, member_repository: OrganizationMemberPort, authorizer: Authorizer) -> None:
        self._member_repository = member_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.GET_OWN_MEMBER_PROFILE)
    def execute(self, actor: Actor, query: GetOwnMemberProfileQuery) -> MemberListItem:
        member = self._member_repository.get_member_by_user_id(query.organization_id, actor.user_id)
        item = (
            None
            if member is None or member.id is None
            else (self._member_repository.get_member_item(query.organization_id, member.id))
        )
        if item is None:
            raise MemberNotFoundError(None)
        return item
