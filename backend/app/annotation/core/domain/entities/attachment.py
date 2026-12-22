from dataclasses import dataclass
from datetime import datetime

from app.annotation.core.domain.exceptions import InvalidAttachmentTargetError
from app.annotation.core.domain.value_objects.file_size import FileSize


@dataclass(frozen=True, slots=True)
class Attachment:
    id: int | None
    uploaded_by_id: int
    file_key: str
    original_name: str
    mime_type: str
    size: FileSize
    task_id: int | None = None
    comment_id: int | None = None
    expense_id: int | None = None
    created_at: datetime | None = None

    def __post_init__(self) -> None:
        targets = {"task_id": self.task_id, "comment_id": self.comment_id, "expense_id": self.expense_id}
        if sum(target is not None for target in targets.values()) != 1:
            raise InvalidAttachmentTargetError(
                targets, "must be exactly one of a task, a comment and an expense."
            )
