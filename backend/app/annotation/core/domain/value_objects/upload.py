from dataclasses import dataclass

from app.annotation.core.domain.constants import (
    ALLOWED_ATTACHMENT_TYPES,
    ATTACHMENT_NAME_MAX_LENGTH,
    MAX_ATTACHMENT_SIZE,
)
from app.annotation.core.domain.exceptions import (
    InvalidAttachmentNameError,
    InvalidAttachmentTypeError,
    InvalidFileSizeError,
)
from app.annotation.core.domain.value_objects.file_size import FileSize


@dataclass(frozen=True, slots=True)
class Upload:
    """
    Name and size of a file being uploaded. The limits are checked only here, not in Attachment,
    so files uploaded under older limits can still be read.
    """

    name: str
    size: FileSize

    def __post_init__(self) -> None:
        if not self.name or len(self.name) > ATTACHMENT_NAME_MAX_LENGTH:
            raise InvalidAttachmentNameError(
                self.name, f"must be between 1 and {ATTACHMENT_NAME_MAX_LENGTH} characters."
            )
        if self.extension not in ALLOWED_ATTACHMENT_TYPES:
            raise InvalidAttachmentTypeError(
                self.name, f"must be one of: {', '.join(ALLOWED_ATTACHMENT_TYPES)}."
            )
        if self.size.value > MAX_ATTACHMENT_SIZE:
            raise InvalidFileSizeError(self.size.value, f"must be at most {MAX_ATTACHMENT_SIZE} bytes.")

    @property
    def extension(self) -> str:
        _stem, dot, extension = self.name.rpartition(".")
        return extension.lower() if dot else ""

    @property
    def mime_type(self) -> str:
        # Taken from the extension, because the type sent by the browser can be anything.
        return ALLOWED_ATTACHMENT_TYPES[self.extension]
