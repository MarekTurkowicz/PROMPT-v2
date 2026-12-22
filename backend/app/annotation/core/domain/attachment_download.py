from dataclasses import dataclass
from typing import BinaryIO

from app.annotation.core.domain.entities.attachment import Attachment


@dataclass(frozen=True, slots=True)
class AttachmentDownload:
    attachment: Attachment
    content: BinaryIO
