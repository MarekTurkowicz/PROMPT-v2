from typing import Protocol

from app.annotation.core.domain.entities.comment import Comment
from app.annotation.core.ports.api.commands.update_comment_command import UpdateCommentCommand
from app.shared.core.ports.api.actor import Actor


class UpdateCommentPort(Protocol):
    def execute(self, actor: Actor, command: UpdateCommentCommand) -> Comment: ...
