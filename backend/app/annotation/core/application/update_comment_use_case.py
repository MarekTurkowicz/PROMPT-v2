from dataclasses import replace

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.annotation.core.domain.entities.comment import Comment
from app.annotation.core.domain.exceptions import CommentNotFoundError, NotCommentAuthorError
from app.annotation.core.domain.value_objects.comment_content import CommentContent
from app.annotation.core.ports.api.commands.update_comment_command import UpdateCommentCommand
from app.annotation.core.ports.api.update_comment_port import UpdateCommentPort
from app.annotation.core.ports.spi.db.repositories.comment_port import CommentPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class UpdateCommentUseCase(UpdateCommentPort):
    def __init__(
        self,
        comment_repository: CommentPort,
        member_repository: OrganizationMemberPort,
        authorizer: Authorizer,
    ) -> None:
        self._comment_repository = comment_repository
        self._member_repository = member_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.UPDATE_COMMENT)
    def execute(self, actor: Actor, command: UpdateCommentCommand) -> Comment:
        comment = self._comment_repository.get_by_id(command.organization_id, command.comment_id)
        if comment is None:
            raise CommentNotFoundError(command.comment_id)

        # Nobody else may change the author's words, not even a moderator or a superuser.
        member = self._member_repository.get_member_by_user_id(command.organization_id, actor.user_id)
        if member is None or member.id != comment.author_id:
            raise NotCommentAuthorError(command.comment_id)

        return self._comment_repository.update_content(
            replace(comment, content=CommentContent(command.content))
        )
