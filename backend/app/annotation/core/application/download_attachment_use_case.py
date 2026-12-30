from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.annotation.core.domain.attachment_download import AttachmentDownload
from app.annotation.core.domain.exceptions import AttachmentNotFoundError
from app.annotation.core.ports.api.download_attachment_port import DownloadAttachmentPort
from app.annotation.core.ports.api.queries.download_attachment_query import DownloadAttachmentQuery
from app.annotation.core.ports.spi.db.repositories.attachment_port import AttachmentPort
from app.annotation.core.ports.spi.storage.file_storage_port import FileStoragePort
from app.shared.core.ports.api.actor import Actor


class DownloadAttachmentUseCase(DownloadAttachmentPort):
    def __init__(
        self,
        attachment_repository: AttachmentPort,
        file_storage: FileStoragePort,
        authorizer: Authorizer,
    ) -> None:
        self._attachment_repository = attachment_repository
        self._file_storage = file_storage
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.DOWNLOAD_ATTACHMENT)
    def execute(self, actor: Actor, query: DownloadAttachmentQuery) -> AttachmentDownload:
        attachment = self._attachment_repository.get_by_id(query.organization_id, query.attachment_id)
        if attachment is None:
            raise AttachmentNotFoundError(query.attachment_id)
        return AttachmentDownload(attachment=attachment, content=self._file_storage.open(attachment.file_key))
