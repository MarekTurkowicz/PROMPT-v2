from typing import Protocol

from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.entities.task import Task
from app.task.core.ports.api.commands.update_task_command import UpdateTaskCommand


class UpdateTaskPort(Protocol):
    def execute(self, actor: Actor, command: UpdateTaskCommand) -> Task: ...
