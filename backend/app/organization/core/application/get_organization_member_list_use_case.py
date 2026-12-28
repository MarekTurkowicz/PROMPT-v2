from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.get_organization_member_list_port import (
    GetOrganizationMemberListPort,
)
from app.organization.core.ports.api.queries.get_organization_member_list_query import (
    GetOrganizationMemberListQuery,
)
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.shared.core.application.read_only import read_only
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetOrganizationMemberListUseCase(GetOrganizationMemberListPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        member_repository: OrganizationMemberPort,
        authorizer: Authorizer,
    ) -> None:
        self._organization_repository = organization_repository
        self._member_repository = member_repository
        self._authorizer = authorizer

    @read_only
    @requires_permission(PermissionEnum.GET_ORGANIZATION_MEMBER_LIST)
    def execute(self, actor: Actor, query: GetOrganizationMemberListQuery) -> EntityListPage[MemberListItem]:
        if self._organization_repository.get_by_id(query.organization_id) is None:
            raise OrganizationNotFoundError(query.organization_id)
        return self._member_repository.get_member_page_for_organization(
            organization_id=query.organization_id,
            search=query.search,
            status=query.status,
            limit=query.limit,
            offset=query.offset,
        )
