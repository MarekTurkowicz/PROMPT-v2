from dataclasses import dataclass
from typing import BinaryIO


@dataclass(frozen=True, slots=True)
class CreateCommentAttachmentCommand:
    organization_id: int
    comment_id: int
    file_name: str
    size_bytes: int
    content: BinaryIO
