from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.entities.member_group import MemberGroup
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.ports.api.get_group_list_port import GetGroupListPort
from app.organization.core.ports.api.queries.get_group_list_query import GetGroupListQuery
from app.organization.core.ports.spi.db.repositories.member_group_port import MemberGroupPort
from app.organization.core.ports.spi.db.repositories.organization_port import OrganizationPort
from app.shared.core.ports.api.actor import Actor


class GetGroupListUseCase(GetGroupListPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        group_repository: MemberGroupPort,
        authorizer: Authorizer,
    ) -> None:
        self._organization_repository = organization_repository
        self._group_repository = group_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.GET_GROUP_LIST)
    def execute(self, actor: Actor, query: GetGroupListQuery) -> list[MemberGroup]:
        if self._organization_repository.get_by_id(query.organization_id) is None:
            raise OrganizationNotFoundError(query.organization_id)
        return self._group_repository.get_groups_for_organization(query.organization_id)
