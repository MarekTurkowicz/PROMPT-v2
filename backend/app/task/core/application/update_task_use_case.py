from dataclasses import replace
from typing import Any

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.project.core.domain.exceptions import ProjectReadOnlyError
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.shared.core.ports.api.actor import Actor
from app.shared.core.utils import is_not_unset
from app.task.core.application.task_lookup import (
    check_parent_project,
    get_organization_task,
    get_selectable_status,
)
from app.task.core.domain.entities.task import Task
from app.task.core.domain.exceptions import InvalidParentTaskError
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority
from app.task.core.ports.api.commands.update_task_command import UpdateTaskCommand
from app.task.core.ports.api.update_task_port import UpdateTaskPort
from app.task.core.ports.spi.db.repositories.task_port import TaskPort
from app.task.core.ports.spi.db.repositories.task_status_port import TaskStatusPort

STATUS_FIELDS = frozenset({"status_id", "status_category", "previous_status_name"})


class UpdateTaskUseCase(UpdateTaskPort):
    def __init__(
        self,
        task_repository: TaskPort,
        status_repository: TaskStatusPort,
        project_repository: ProjectPort,
        authorizer: Authorizer,
    ) -> None:
        self._task_repository = task_repository
        self._status_repository = status_repository
        self._project_repository = project_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.UPDATE_TASK)
    def execute(self, actor: Actor, command: UpdateTaskCommand) -> Task:
        task, project = get_organization_task(
            self._task_repository, self._project_repository, command.organization_id, command.task_id
        )
        if project.status.is_read_only:
            raise ProjectReadOnlyError(task.project_id)

        changes = _simple_changes(command)
        if is_not_unset(command.parent_id) and command.parent_id != task.parent_id:
            if command.parent_id is not None:
                self._check_parent(task, command.task_id, command.parent_id)
            changes["parent_id"] = command.parent_id

        updated = replace(task, **changes)
        fields = frozenset(changes)
        # The current status may already be archived, so sending it again is not a new choice.
        if is_not_unset(command.status_id) and command.status_id != task.status_id:
            status = get_selectable_status(self._status_repository, project, command.status_id)
            updated = updated.with_status(status)
            fields |= STATUS_FIELDS
        if not fields:
            return task
        return self._task_repository.update_obj(updated, fields)

    def _check_parent(self, task: Task, task_id: int, parent_id: int) -> None:
        check_parent_project(self._task_repository, parent_id, task.project_id)
        descendant_ids = {subtask.id for subtask in self._task_repository.get_descendants(task_id)}
        if parent_id == task_id or parent_id in descendant_ids:
            raise InvalidParentTaskError(parent_id, "must not be the task itself or one of its subtasks.")


def _simple_changes(command: UpdateTaskCommand) -> dict[str, Any]:
    changes: dict[str, Any] = {
        name: value
        for name in ("title", "description", "start_date", "due_date")
        if is_not_unset(value := getattr(command, name))
    }
    if is_not_unset(command.priority):
        changes["priority"] = Priority(command.priority)
    if is_not_unset(command.est_hours):
        changes["est_hours"] = None if command.est_hours is None else EstimatedHours(command.est_hours)
    return changes
