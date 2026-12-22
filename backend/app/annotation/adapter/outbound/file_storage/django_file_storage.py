import logging
from datetime import UTC, datetime
from typing import BinaryIO, cast
from uuid import uuid4

from django.core.files import File
from django.core.files.storage import default_storage

from app.annotation.core.domain.exceptions import StoredFileNotFoundError
from app.annotation.core.ports.spi.storage.file_storage_port import FileStoragePort

logger = logging.getLogger(__name__)


class DjangoFileStorage(FileStoragePort):
    """Files under MEDIA_ROOT; another place (e.g. S3) only needs another STORAGES setting."""

    def save(self, content: BinaryIO, extension: str) -> str:
        key = f"attachments/{datetime.now(UTC):%Y/%m}/{uuid4().hex}.{extension}"
        return default_storage.save(key, File(content))

    def open(self, key: str) -> BinaryIO:
        try:
            return cast(BinaryIO, default_storage.open(key, "rb"))
        except FileNotFoundError as error:
            raise StoredFileNotFoundError(key) from error

    def delete(self, key: str) -> None:
        try:
            default_storage.delete(key)
        except OSError:
            logger.exception("Could not delete the stored file %s", key)
