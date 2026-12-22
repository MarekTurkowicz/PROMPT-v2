from typing import Protocol

from app.annotation.core.domain.comment_thread import CommentThread
from app.annotation.core.ports.api.queries.get_comment_list_query import GetCommentListQuery
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetCommentListPort(Protocol):
    def execute(self, actor: Actor, query: GetCommentListQuery) -> EntityListPage[CommentThread]: ...
