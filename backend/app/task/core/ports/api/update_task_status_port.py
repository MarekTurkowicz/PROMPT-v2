from typing import Protocol

from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.ports.api.commands.update_task_status_command import UpdateTaskStatusCommand


class UpdateTaskStatusPort(Protocol):
    def execute(self, actor: Actor, command: UpdateTaskStatusCommand) -> TaskStatus: ...
