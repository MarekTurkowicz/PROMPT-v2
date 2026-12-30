from typing import Protocol

from app.shared.core.ports.api.actor import Actor
from app.task.core.ports.api.commands.reorder_task_statuses_command import ReorderTaskStatusesCommand


class ReorderTaskStatusesPort(Protocol):
    def execute(self, actor: Actor, command: ReorderTaskStatusesCommand) -> None: ...
