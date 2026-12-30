from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.annotation.core.domain.exceptions import CommentNotFoundError
from app.annotation.core.ports.api.commands.delete_comment_command import DeleteCommentCommand
from app.annotation.core.ports.api.delete_comment_port import DeleteCommentPort
from app.annotation.core.ports.spi.db.repositories.attachment_port import AttachmentPort
from app.annotation.core.ports.spi.db.repositories.comment_port import CommentPort
from app.annotation.core.ports.spi.storage.file_storage_port import FileStoragePort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class DeleteCommentUseCase(DeleteCommentPort):
    def __init__(
        self,
        comment_repository: CommentPort,
        attachment_repository: AttachmentPort,
        member_repository: OrganizationMemberPort,
        file_storage: FileStoragePort,
        authorizer: Authorizer,
    ) -> None:
        self._comment_repository = comment_repository
        self._attachment_repository = attachment_repository
        self._member_repository = member_repository
        self._file_storage = file_storage
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.DELETE_COMMENT)
    def execute(self, actor: Actor, command: DeleteCommentCommand) -> None:
        comment = self._comment_repository.get_by_id(command.organization_id, command.comment_id)
        if comment is None:
            raise CommentNotFoundError(command.comment_id)

        member = self._member_repository.get_member_by_user_id(command.organization_id, actor.user_id)
        if member is None or member.id != comment.author_id:
            self._authorizer.authorize(actor, PermissionEnum.MODERATE_COMMENTS, command.organization_id)

        # Read before the delete, because the attachment rows disappear together with the comments.
        file_keys = self._attachment_repository.get_file_keys_for_thread(command.comment_id)
        self._comment_repository.delete_with_replies(command.comment_id)
        for file_key in file_keys:
            self._file_storage.delete(file_key)
