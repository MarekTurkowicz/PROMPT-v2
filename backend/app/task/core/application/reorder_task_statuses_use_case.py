from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.exceptions import InvalidTaskStatusOrderError
from app.task.core.ports.api.commands.reorder_task_statuses_command import ReorderTaskStatusesCommand
from app.task.core.ports.api.reorder_task_statuses_port import ReorderTaskStatusesPort
from app.task.core.ports.spi.db.repositories.task_status_port import TaskStatusPort


class ReorderTaskStatusesUseCase(ReorderTaskStatusesPort):
    def __init__(self, status_repository: TaskStatusPort, authorizer: Authorizer) -> None:
        self._status_repository = status_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.REORDER_TASK_STATUSES)
    def execute(self, actor: Actor, command: ReorderTaskStatusesCommand) -> None:
        existing = self._status_repository.get_all_for_organization(command.organization_id)
        active_ids = [status.id for status in existing if status.is_active and status.id is not None]
        if sorted(command.status_ids) != sorted(active_ids):
            raise InvalidTaskStatusOrderError(
                command.status_ids, "must contain every active status of the organization exactly once."
            )
        archived_ids = tuple(
            status.id for status in existing if not status.is_active and status.id is not None
        )
        self._status_repository.set_order(command.status_ids + archived_ids)
