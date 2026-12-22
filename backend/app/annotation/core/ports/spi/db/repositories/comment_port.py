from typing import Protocol

from app.annotation.core.domain.comment_thread import CommentThread
from app.annotation.core.domain.entities.comment import Comment
from app.shared.core.domain.entity_list_page import EntityListPage


class CommentPort(Protocol):
    def get_by_id(self, comment_id: int) -> Comment | None: ...

    def get_thread_page(
        self,
        task_id: int | None,
        project_id: int | None,
        limit: int,
        offset: int,
    ) -> EntityListPage[CommentThread]:
        """Page over the threads; every thread has all its replies."""

    def create_obj(self, comment: Comment) -> Comment: ...
