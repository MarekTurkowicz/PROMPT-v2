from typing import Protocol

from app.annotation.core.ports.api.commands.delete_comment_command import DeleteCommentCommand
from app.shared.core.ports.api.actor import Actor


class DeleteCommentPort(Protocol):
    def execute(self, actor: Actor, command: DeleteCommentCommand) -> None: ...
