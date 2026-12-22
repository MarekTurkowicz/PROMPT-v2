from dataclasses import replace

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.enums.task_status_skip_reason import TaskStatusSkipReason
from app.task.core.domain.task_status_results import DeleteTaskStatusesResult, SkippedTaskStatus
from app.task.core.ports.api.commands.delete_task_statuses_command import DeleteTaskStatusesCommand
from app.task.core.ports.api.delete_task_statuses_port import DeleteTaskStatusesPort
from app.task.core.ports.spi.db.repositories.task_status_port import TaskStatusPort


class DeleteTaskStatusesUseCase(DeleteTaskStatusesPort):
    """
    Open tasks of a deleted status are left without one, so somebody has to decide about them.
    Finished tasks must stay finished, so their status is only archived.
    """

    def __init__(self, status_repository: TaskStatusPort, authorizer: Authorizer) -> None:
        self._status_repository = status_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.DELETE_TASK_STATUSES)
    def execute(self, actor: Actor, command: DeleteTaskStatusesCommand) -> DeleteTaskStatusesResult:
        existing = {
            status.id: status
            for status in self._status_repository.get_all_for_organization(command.organization_id)
        }
        deleted: list[int] = []
        archived: list[int] = []
        skipped: list[SkippedTaskStatus] = []
        tasks_without_status = 0

        for status_id in dict.fromkeys(command.status_ids):
            status = existing.get(status_id)
            if status is None:
                skipped.append(SkippedTaskStatus(status_id, TaskStatusSkipReason.STATUS_NOT_FOUND))
            elif status.is_default:
                skipped.append(SkippedTaskStatus(status_id, TaskStatusSkipReason.DEFAULT_STATUS))
            elif not status.category.is_closed:
                tasks_without_status += self._status_repository.delete_and_clear_tasks(status_id)
                deleted.append(status_id)
            elif self._status_repository.delete_if_unused(status_id):
                deleted.append(status_id)
            else:
                self._status_repository.update_obj(replace(status, is_active=False))
                archived.append(status_id)

        return DeleteTaskStatusesResult(
            deleted_status_ids=tuple(deleted),
            archived_status_ids=tuple(archived),
            tasks_without_status=tasks_without_status,
            skipped=tuple(skipped),
        )
