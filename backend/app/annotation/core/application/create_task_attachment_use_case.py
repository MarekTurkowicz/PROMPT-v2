from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.annotation.core.domain.entities.attachment import Attachment
from app.annotation.core.domain.exceptions import NotActiveMemberError
from app.annotation.core.domain.value_objects.file_size import FileSize
from app.annotation.core.domain.value_objects.upload import Upload
from app.annotation.core.ports.api.commands.create_task_attachment_command import CreateTaskAttachmentCommand
from app.annotation.core.ports.api.create_task_attachment_port import CreateTaskAttachmentPort
from app.annotation.core.ports.spi.db.repositories.attachment_port import AttachmentPort
from app.annotation.core.ports.spi.storage.file_storage_port import FileStoragePort
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.exceptions import TaskNotFoundError
from app.task.core.ports.spi.db.repositories.task_port import TaskPort


class CreateTaskAttachmentUseCase(CreateTaskAttachmentPort):
    def __init__(
        self,
        attachment_repository: AttachmentPort,
        task_repository: TaskPort,
        member_repository: OrganizationMemberPort,
        file_storage: FileStoragePort,
        authorizer: Authorizer,
    ) -> None:
        self._attachment_repository = attachment_repository
        self._task_repository = task_repository
        self._member_repository = member_repository
        self._file_storage = file_storage
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.CREATE_ATTACHMENT)
    def execute(self, actor: Actor, command: CreateTaskAttachmentCommand) -> Attachment:
        if not self._task_repository.exists_in_organization(command.task_id, command.organization_id):
            raise TaskNotFoundError(command.task_id)

        uploader = self._member_repository.get_member_by_user_id(command.organization_id, actor.user_id)
        if uploader is None or uploader.id is None or uploader.status is not MemberStatus.ACTIVE:
            raise NotActiveMemberError(actor.user_id, command.organization_id)

        upload = Upload(name=command.file_name, size=FileSize(command.size_bytes))
        file_key = self._file_storage.save(command.content, upload.extension)
        try:
            return self._attachment_repository.create_obj(
                Attachment(
                    id=None,
                    uploaded_by_id=uploader.id,
                    file_key=file_key,
                    original_name=upload.name,
                    mime_type=upload.mime_type,
                    size=upload.size,
                    task_id=command.task_id,
                )
            )
        except Exception:
            # A database transaction does not cover the storage, so the file has to be removed here.
            self._file_storage.delete(file_key)
            raise
