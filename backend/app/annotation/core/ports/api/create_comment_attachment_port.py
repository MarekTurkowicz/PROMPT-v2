from typing import Protocol

from app.annotation.core.domain.entities.attachment import Attachment
from app.annotation.core.ports.api.commands.create_comment_attachment_command import (
    CreateCommentAttachmentCommand,
)
from app.shared.core.ports.api.actor import Actor


class CreateCommentAttachmentPort(Protocol):
    def execute(self, actor: Actor, command: CreateCommentAttachmentCommand) -> Attachment: ...
