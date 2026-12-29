from dataclasses import replace

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.project.core.domain.value_objects.color import Color
from app.shared.core.ports.api.actor import Actor
from app.shared.core.ports.api.unset import Unset
from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.domain.exceptions import (
    DefaultTaskStatusRequiredError,
    TaskStatusNameTakenError,
    TaskStatusNotFoundError,
)
from app.task.core.ports.api.commands.update_task_status_command import UpdateTaskStatusCommand
from app.task.core.ports.api.update_task_status_port import UpdateTaskStatusPort
from app.task.core.ports.spi.db.repositories.task_status_port import TaskStatusPort


class UpdateTaskStatusUseCase(UpdateTaskStatusPort):
    def __init__(self, status_repository: TaskStatusPort, authorizer: Authorizer) -> None:
        self._status_repository = status_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.UPDATE_TASK_STATUS)
    def execute(self, actor: Actor, command: UpdateTaskStatusCommand) -> TaskStatus:
        existing = self._status_repository.get_all_for_organization(command.organization_id)
        status = next((status for status in existing if status.id == command.status_id), None)
        if status is None:
            raise TaskStatusNotFoundError(command.status_id)
        if status.is_default and (command.is_default is False or command.is_active is False):
            raise DefaultTaskStatusRequiredError(command.status_id)

        updated = replace(
            status,
            name=status.name if isinstance(command.name, Unset) else command.name,
            color=status.color if isinstance(command.color, Unset) else Color(command.color),
            is_default=status.is_default if isinstance(command.is_default, Unset) else command.is_default,
            is_active=status.is_active if isinstance(command.is_active, Unset) else command.is_active,
        )
        if any(other.name == updated.name and other.id != updated.id for other in existing):
            raise TaskStatusNameTakenError(updated.name)
        changed = tuple(
            name
            for name in ("name", "color", "is_default", "is_active")
            if not isinstance(getattr(command, name), Unset)
        )
        return self._status_repository.update_obj(updated, changed)
