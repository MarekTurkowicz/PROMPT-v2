from typing import Protocol

from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.entities.task import Task
from app.task.core.ports.api.commands.create_task_command import CreateTaskCommand


class CreateTaskPort(Protocol):
    def execute(self, actor: Actor, command: CreateTaskCommand) -> Task: ...
