from dataclasses import dataclass

from app.annotation.core.domain.entities.attachment import Attachment


@dataclass(frozen=True, slots=True)
class AttachmentListItem:
    attachment: Attachment
    uploader_first_name: str
    uploader_last_name: str
