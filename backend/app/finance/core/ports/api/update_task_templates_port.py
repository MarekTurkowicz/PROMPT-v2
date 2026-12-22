from typing import Protocol

from app.finance.core.domain.task_template_bulk_results import UpdateTaskTemplatesResult
from app.finance.core.ports.api.commands.update_task_templates_command import UpdateTaskTemplatesCommand
from app.shared.core.ports.api.actor import Actor


class UpdateTaskTemplatesPort(Protocol):
    def execute(self, actor: Actor, command: UpdateTaskTemplatesCommand) -> UpdateTaskTemplatesResult: ...
