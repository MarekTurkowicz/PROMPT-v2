from typing import Protocol

from app.annotation.core.ports.api.commands.delete_attachment_command import DeleteAttachmentCommand
from app.shared.core.ports.api.actor import Actor


class DeleteAttachmentPort(Protocol):
    def execute(self, actor: Actor, command: DeleteAttachmentCommand) -> None: ...
