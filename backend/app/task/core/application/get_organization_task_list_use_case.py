from datetime import UTC, datetime

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.shared.core.application.read_only import read_only
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.entities.task import Task
from app.task.core.ports.api.get_organization_task_list_port import (
    GetOrganizationTaskListPort,
)
from app.task.core.ports.api.queries.get_organization_task_list_query import (
    GetOrganizationTaskListQuery,
)
from app.task.core.ports.spi.db.repositories.task_port import TaskPort


class GetOrganizationTaskGetUseCase(GetOrganizationTaskListPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        task_query_repository: TaskPort,
        authorizer: Authorizer,
    ) -> None:
        self._organization_repository = organization_repository
        self._task_query_repository = task_query_repository
        self._authorizer = authorizer

    @read_only
    @requires_permission(PermissionEnum.GET_TASK_LIST)
    def execute(self, actor: Actor, query: GetOrganizationTaskListQuery) -> EntityListPage[Task]:
        organization = self._organization_repository.get_by_id(query.organization_id)
        if organization is None:
            raise OrganizationNotFoundError(query.organization_id)

        today = organization.settings.local_date(datetime.now(UTC))

        page = self._task_query_repository.get_task_page_for_organization(
            organization_id=query.organization_id,
            today=today,
            project_id=query.project_id,
            only_overdue=query.overdue is True,
            limit=query.limit,
            offset=query.offset,
        )
        return page
