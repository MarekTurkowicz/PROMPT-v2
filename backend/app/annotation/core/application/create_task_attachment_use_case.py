from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.annotation.core.application.attachment_uploader import AttachmentUploader
from app.annotation.core.domain.entities.attachment import Attachment
from app.annotation.core.domain.exceptions import NotActiveMemberError
from app.annotation.core.domain.value_objects.file_size import FileSize
from app.annotation.core.domain.value_objects.upload import Upload
from app.annotation.core.ports.api.commands.create_task_attachment_command import CreateTaskAttachmentCommand
from app.annotation.core.ports.api.create_task_attachment_port import CreateTaskAttachmentPort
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
        task_repository: TaskPort,
        member_repository: OrganizationMemberPort,
        uploader: AttachmentUploader,
        authorizer: Authorizer,
    ) -> None:
        self._task_repository = task_repository
        self._member_repository = member_repository
        self._uploader = uploader
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.CREATE_ATTACHMENT)
    def execute(self, actor: Actor, command: CreateTaskAttachmentCommand) -> Attachment:
        if not self._task_repository.exists_in_organization(command.task_id, command.organization_id):
            raise TaskNotFoundError(command.task_id)

        member = self._member_repository.get_member_by_user_id(command.organization_id, actor.user_id)
        if member is None or member.id is None or member.status is not MemberStatus.ACTIVE:
            raise NotActiveMemberError(actor.user_id, command.organization_id)

        return self._uploader.upload(
            Upload(name=command.file_name, size=FileSize(command.size_bytes)),
            command.content,
            uploaded_by_id=member.id,
            task_id=command.task_id,
        )
