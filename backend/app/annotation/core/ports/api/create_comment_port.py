from typing import Protocol

from app.annotation.core.domain.entities.comment import Comment
from app.annotation.core.ports.api.commands.create_comment_command import CreateCommentCommand
from app.shared.core.ports.api.actor import Actor


class CreateCommentPort(Protocol):
    def execute(self, actor: Actor, command: CreateCommentCommand) -> Comment: ...
