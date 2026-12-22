from dataclasses import dataclass
from typing import BinaryIO


@dataclass(frozen=True, slots=True)
class CreateTaskAttachmentCommand:
    organization_id: int
    task_id: int
    file_name: str
    size_bytes: int
    content: BinaryIO
