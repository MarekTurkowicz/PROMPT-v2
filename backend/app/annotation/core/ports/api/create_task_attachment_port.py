from typing import Protocol

from app.annotation.core.domain.entities.attachment import Attachment
from app.annotation.core.ports.api.commands.create_task_attachment_command import CreateTaskAttachmentCommand
from app.shared.core.ports.api.actor import Actor


class CreateTaskAttachmentPort(Protocol):
    def execute(self, actor: Actor, command: CreateTaskAttachmentCommand) -> Attachment: ...
