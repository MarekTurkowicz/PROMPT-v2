from typing import Protocol

from app.annotation.core.domain.comment_thread import CommentThread
from app.annotation.core.domain.entities.comment import Comment
from app.shared.core.domain.entity_list_page import EntityListPage


class CommentPort(Protocol):
    def get_by_id(self, organization_id: int, comment_id: int) -> Comment | None: ...

    def get_thread_page(
        self,
        task_id: int | None,
        project_id: int | None,
        limit: int,
        offset: int,
    ) -> EntityListPage[CommentThread]:
        """Page over the threads; every thread has all its replies."""

    def count_replies(self, comment_id: int) -> int: ...

    def create_obj(self, comment: Comment) -> Comment: ...

    def update_content(self, comment: Comment) -> Comment:
        """Save the content only. Raises CommentNotFoundError when the comment was deleted meanwhile."""

    def delete_with_replies(self, comment_id: int) -> None: ...
