from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.project.core.application.milestone_support import check_project
from app.project.core.domain.entities.milestone_progress import MilestoneProgress
from app.project.core.ports.api.get_milestone_list_port import GetMilestoneListPort
from app.project.core.ports.api.queries.get_milestone_list_query import GetMilestoneListQuery
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetMilestoneListUseCase(GetMilestoneListPort):
    def __init__(self, project_repository: ProjectPort, authorizer: Authorizer) -> None:
        self._project_repository = project_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.GET_MILESTONES)
    def execute(self, actor: Actor, query: GetMilestoneListQuery) -> EntityListPage[MilestoneProgress]:
        check_project(self._project_repository, query.organization_id, query.project_id)
        return self._project_repository.get_milestone_page(
            project_id=query.project_id,
            limit=query.limit,
            offset=query.offset,
        )
