from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.exceptions import MemberNotFoundError
from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.get_organization_member_port import GetOrganizationMemberPort
from app.organization.core.ports.api.queries.get_organization_member_query import (
    GetOrganizationMemberQuery,
)
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class GetOrganizationMemberUseCase(GetOrganizationMemberPort):
    def __init__(self, member_repository: OrganizationMemberPort, authorizer: Authorizer) -> None:
        self._member_repository = member_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.GET_ORGANIZATION_MEMBER_LIST)
    def execute(self, actor: Actor, query: GetOrganizationMemberQuery) -> MemberListItem:
        item = self._member_repository.get_member_item(query.organization_id, query.member_id)
        if item is None:
            raise MemberNotFoundError(query.member_id)
        return item
