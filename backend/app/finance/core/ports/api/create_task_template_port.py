from typing import Protocol

from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.ports.api.commands.create_task_template_command import CreateTaskTemplateCommand
from app.shared.core.ports.api.actor import Actor


class CreateTaskTemplatePort(Protocol):
    def execute(self, actor: Actor, command: CreateTaskTemplateCommand) -> TaskTemplate: ...
