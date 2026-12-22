from dataclasses import dataclass
from datetime import datetime

from app.annotation.core.domain.exceptions import InvalidCommentTargetError
from app.annotation.core.domain.value_objects.comment_content import CommentContent


@dataclass(frozen=True, slots=True)
class Comment:
    id: int | None
    author_id: int
    content: CommentContent
    task_id: int | None = None
    project_id: int | None = None
    parent_id: int | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        if (self.task_id is None) == (self.project_id is None):
            raise InvalidCommentTargetError(
                {"task_id": self.task_id, "project_id": self.project_id},
                "must be exactly one of a task and a project.",
            )

    def can_be_replied_in(self, task_id: int | None, project_id: int | None) -> bool:
        is_reply = self.parent_id is not None
        return not is_reply and (self.task_id, self.project_id) == (task_id, project_id)
