from collections.abc import Iterable
from dataclasses import replace

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.project.core.domain.enums.status_category import StatusCategory
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.domain.enums.task_status_skip_reason import TaskStatusSkipReason
from app.task.core.domain.exceptions import InvalidDefaultTaskStatusError
from app.task.core.domain.task_status_results import DeleteTaskStatusesResult, SkippedTaskStatus
from app.task.core.ports.api.commands.delete_task_statuses_command import DeleteTaskStatusesCommand
from app.task.core.ports.api.delete_task_statuses_port import DeleteTaskStatusesPort
from app.task.core.ports.spi.db.repositories.task_status_port import TaskStatusPort


class DeleteTaskStatusesUseCase(DeleteTaskStatusesPort):
    """
    Open tasks of a deleted status are left without one, so somebody has to decide about them.
    Finished tasks must stay finished, so their status is only archived.
    The default status is deleted only when the new default one is given.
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
        status_ids = tuple(dict.fromkeys(command.status_ids))
        candidates = _default_candidates(existing.values(), status_ids)
        deleted: list[int] = []
        archived: list[int] = []
        skipped: list[SkippedTaskStatus] = []
        tasks_without_status = 0
        suggested_default_id = None

        default = next((status for status in existing.values() if status.is_default), None)
        if default is not None and default.id in status_ids and candidates:
            if command.new_default_status_id is None:
                suggested_default_id = candidates[0].id
            else:
                # Before anything is deleted, so an error cannot leave the organization without a default.
                self._set_default(candidates, command.new_default_status_id)
                existing[default.id] = replace(default, is_default=False)

        for status_id in status_ids:
            status = existing.get(status_id)
            if status is None:
                skipped.append(SkippedTaskStatus(status_id, TaskStatusSkipReason.STATUS_NOT_FOUND))
            elif status.is_default:
                reason = (
                    TaskStatusSkipReason.DEFAULT_STATUS
                    if candidates
                    else TaskStatusSkipReason.NO_OTHER_DEFAULT
                )
                skipped.append(SkippedTaskStatus(status_id, reason))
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
            suggested_default_status_id=suggested_default_id,
        )

    def _set_default(self, candidates: list[TaskStatus], status_id: int) -> None:
        new_default = next((status for status in candidates if status.id == status_id), None)
        if new_default is None:
            raise InvalidDefaultTaskStatusError(
                status_id, "must be an active status for open tasks that is not being deleted."
            )
        self._status_repository.update_obj(replace(new_default, is_default=True))


def _default_candidates(statuses: Iterable[TaskStatus], deleted_ids: tuple[int, ...]) -> list[TaskStatus]:
    """The best one first. A closed status would make every new task finished from the start."""
    candidates = [
        status
        for status in statuses
        if status.is_active and not status.category.is_closed and status.id not in deleted_ids
    ]
    return sorted(candidates, key=lambda status: status.category is not StatusCategory.TODO)
