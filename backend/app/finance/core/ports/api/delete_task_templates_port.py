from typing import Protocol

from app.finance.core.domain.task_template_bulk_results import DeleteTaskTemplatesResult
from app.finance.core.ports.api.commands.delete_task_templates_command import DeleteTaskTemplatesCommand
from app.shared.core.ports.api.actor import Actor


class DeleteTaskTemplatesPort(Protocol):
    def execute(self, actor: Actor, command: DeleteTaskTemplatesCommand) -> DeleteTaskTemplatesResult: ...
