from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.shared.core.ports.api.actor import Actor
from app.task.core.application.task_lookup import get_organization_task
from app.task.core.domain.task_details import TaskDetails
from app.task.core.ports.api.get_task_details_port import GetTaskDetailsPort
from app.task.core.ports.api.queries.get_task_details_query import GetTaskDetailsQuery
from app.task.core.ports.spi.db.repositories.task_port import TaskPort


class GetTaskDetailsUseCase(GetTaskDetailsPort):
    def __init__(
        self, task_repository: TaskPort, project_repository: ProjectPort, authorizer: Authorizer
    ) -> None:
        self._task_repository = task_repository
        self._project_repository = project_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.GET_TASK_DETAILS)
    def execute(self, actor: Actor, query: GetTaskDetailsQuery) -> TaskDetails:
        task, _ = get_organization_task(
            self._task_repository, self._project_repository, query.organization_id, query.task_id
        )
        descendants = self._task_repository.get_descendants(query.task_id)
        return TaskDetails(
            task=task,
            subtasks=tuple(subtask for subtask in descendants if subtask.parent_id == query.task_id),
            subtask_count=len(descendants),
            open_subtask_count=sum(not subtask.status_category.is_closed for subtask in descendants),
        )
