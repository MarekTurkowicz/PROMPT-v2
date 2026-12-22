from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.annotation.core.application.attachment_uploader import AttachmentUploader
from app.annotation.core.domain.entities.attachment import Attachment
from app.annotation.core.domain.exceptions import CommentNotFoundError, NotCommentAuthorError
from app.annotation.core.domain.value_objects.file_size import FileSize
from app.annotation.core.domain.value_objects.upload import Upload
from app.annotation.core.ports.api.commands.create_comment_attachment_command import (
    CreateCommentAttachmentCommand,
)
from app.annotation.core.ports.api.create_comment_attachment_port import CreateCommentAttachmentPort
from app.annotation.core.ports.spi.db.repositories.comment_port import CommentPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class CreateCommentAttachmentUseCase(CreateCommentAttachmentPort):
    def __init__(
        self,
        comment_repository: CommentPort,
        member_repository: OrganizationMemberPort,
        uploader: AttachmentUploader,
        authorizer: Authorizer,
    ) -> None:
        self._comment_repository = comment_repository
        self._member_repository = member_repository
        self._uploader = uploader
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.CREATE_ATTACHMENT)
    def execute(self, actor: Actor, command: CreateCommentAttachmentCommand) -> Attachment:
        comment = self._comment_repository.get_by_id(command.organization_id, command.comment_id)
        if comment is None:
            raise CommentNotFoundError(command.comment_id)

        member = self._member_repository.get_member_by_user_id(command.organization_id, actor.user_id)
        if member is None or member.id != comment.author_id:
            raise NotCommentAuthorError(command.comment_id)

        return self._uploader.upload(
            Upload(name=command.file_name, size=FileSize(command.size_bytes)),
            command.content,
            uploaded_by_id=comment.author_id,
            comment_id=command.comment_id,
        )
