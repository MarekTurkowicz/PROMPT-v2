from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.project.core.domain.entities.project import Project
from app.project.core.ports.api.get_organization_project_list_port import (
    GetOrganizationProjectListPort,
)
from app.project.core.ports.api.queries.get_organization_project_list_query import (
    GetOrganizationProjectListQuery,
)
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.shared.core.application.read_only import read_only
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetOrganizationProjectListUseCase(GetOrganizationProjectListPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        project_repository: ProjectPort,
        authorizer: Authorizer,
    ) -> None:
        self._organization_repository = organization_repository
        self._project_repository = project_repository
        self._authorizer = authorizer

    @read_only
    @requires_permission(PermissionEnum.GET_PROJECT_LIST)
    def execute(self, actor: Actor, query: GetOrganizationProjectListQuery) -> EntityListPage[Project]:
        if self._organization_repository.get_by_id(query.organization_id) is None:
            raise OrganizationNotFoundError(query.organization_id)

        return self._project_repository.get_project_page_for_organization(
            organization_id=query.organization_id,
            limit=query.limit,
            offset=query.offset,
        )
