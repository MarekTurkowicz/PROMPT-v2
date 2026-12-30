from typing import BinaryIO

from app.annotation.core.domain.entities.attachment import Attachment
from app.annotation.core.domain.value_objects.upload import Upload
from app.annotation.core.ports.spi.db.repositories.attachment_port import AttachmentPort
from app.annotation.core.ports.spi.storage.file_storage_port import FileStoragePort


class AttachmentUploader:
    def __init__(self, attachment_repository: AttachmentPort, file_storage: FileStoragePort) -> None:
        self._attachment_repository = attachment_repository
        self._file_storage = file_storage

    def upload(
        self,
        upload: Upload,
        content: BinaryIO,
        uploaded_by_id: int,
        task_id: int | None = None,
        comment_id: int | None = None,
    ) -> Attachment:
        file_key = self._file_storage.save(content, upload.extension)
        try:
            return self._attachment_repository.create_obj(
                Attachment(
                    id=None,
                    uploaded_by_id=uploaded_by_id,
                    file_key=file_key,
                    original_name=upload.name,
                    mime_type=upload.mime_type,
                    size=upload.size,
                    task_id=task_id,
                    comment_id=comment_id,
                )
            )
        except Exception:
            # A database transaction does not cover the storage, so the file has to be removed here.
            self._file_storage.delete(file_key)
            raise
