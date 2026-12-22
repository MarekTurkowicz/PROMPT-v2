from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.annotation.core.domain.exceptions import AttachmentNotFoundError
from app.annotation.core.ports.api.commands.delete_attachment_command import DeleteAttachmentCommand
from app.annotation.core.ports.api.delete_attachment_port import DeleteAttachmentPort
from app.annotation.core.ports.spi.db.repositories.attachment_port import AttachmentPort
from app.annotation.core.ports.spi.storage.file_storage_port import FileStoragePort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class DeleteAttachmentUseCase(DeleteAttachmentPort):
    def __init__(
        self,
        attachment_repository: AttachmentPort,
        member_repository: OrganizationMemberPort,
        file_storage: FileStoragePort,
        authorizer: Authorizer,
    ) -> None:
        self._attachment_repository = attachment_repository
        self._member_repository = member_repository
        self._file_storage = file_storage
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.DELETE_ATTACHMENT)
    def execute(self, actor: Actor, command: DeleteAttachmentCommand) -> None:
        attachment = self._attachment_repository.get_by_id(command.organization_id, command.attachment_id)
        if attachment is None:
            raise AttachmentNotFoundError(command.attachment_id)

        member = self._member_repository.get_member_by_user_id(command.organization_id, actor.user_id)
        if member is None or member.id != attachment.uploaded_by_id:
            self._authorizer.authorize(actor, PermissionEnum.MODERATE_ATTACHMENTS, command.organization_id)

        # The row goes first: a leftover file is harmless, a row without its file is a broken attachment.
        self._attachment_repository.delete_by_id(command.attachment_id)
        self._file_storage.delete(attachment.file_key)
