from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.ports.spi.db.repositories.organization_port import OrganizationPort
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.task_status_results import TaskStatusListItem
from app.task.core.ports.api.get_task_status_list_port import GetTaskStatusListPort
from app.task.core.ports.api.queries.get_task_status_list_query import GetTaskStatusListQuery
from app.task.core.ports.spi.db.repositories.task_status_port import TaskStatusPort


class GetTaskStatusListUseCase(GetTaskStatusListPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        status_repository: TaskStatusPort,
        authorizer: Authorizer,
    ) -> None:
        self._organization_repository = organization_repository
        self._status_repository = status_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.GET_TASK_STATUS_LIST)
    def execute(self, actor: Actor, query: GetTaskStatusListQuery) -> list[TaskStatusListItem]:
        if self._organization_repository.get_by_id(query.organization_id) is None:
            raise OrganizationNotFoundError(query.organization_id)

        counts = self._status_repository.get_task_counts(query.organization_id)
        return [
            TaskStatusListItem(status=status, task_count=0 if status.id is None else counts.get(status.id, 0))
            for status in self._status_repository.get_all_for_organization(query.organization_id)
        ]
