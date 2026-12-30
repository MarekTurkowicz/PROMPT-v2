from typing import Protocol

from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.ports.api.commands.update_task_template_command import UpdateTaskTemplateCommand
from app.shared.core.ports.api.actor import Actor


class UpdateTaskTemplatePort(Protocol):
    def execute(self, actor: Actor, command: UpdateTaskTemplateCommand) -> TaskTemplate: ...
