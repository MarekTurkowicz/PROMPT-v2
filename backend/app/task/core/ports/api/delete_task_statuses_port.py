from typing import Protocol

from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.task_status_results import DeleteTaskStatusesResult
from app.task.core.ports.api.commands.delete_task_statuses_command import DeleteTaskStatusesCommand


class DeleteTaskStatusesPort(Protocol):
    def execute(self, actor: Actor, command: DeleteTaskStatusesCommand) -> DeleteTaskStatusesResult: ...
