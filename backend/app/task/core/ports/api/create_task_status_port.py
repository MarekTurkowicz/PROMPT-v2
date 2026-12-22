from typing import Protocol

from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.ports.api.commands.create_task_status_command import CreateTaskStatusCommand


class CreateTaskStatusPort(Protocol):
    def execute(self, actor: Actor, command: CreateTaskStatusCommand) -> TaskStatus: ...
