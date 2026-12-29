from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.annotation.core.application.comment_target_checker import CommentTargetChecker
from app.annotation.core.domain.comment_thread import CommentThread
from app.annotation.core.ports.api.get_comment_list_port import GetCommentListPort
from app.annotation.core.ports.api.queries.get_comment_list_query import GetCommentListQuery
from app.annotation.core.ports.spi.db.repositories.comment_port import CommentPort
from app.shared.core.application.read_only import read_only
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetCommentListUseCase(GetCommentListPort):
    def __init__(
        self,
        comment_repository: CommentPort,
        target_checker: CommentTargetChecker,
        authorizer: Authorizer,
    ) -> None:
        self._comment_repository = comment_repository
        self._target_checker = target_checker
        self._authorizer = authorizer

    @read_only
    @requires_permission(PermissionEnum.GET_COMMENT_LIST)
    def execute(self, actor: Actor, query: GetCommentListQuery) -> EntityListPage[CommentThread]:
        self._target_checker.check(query.organization_id, query.task_id, query.project_id)
        return self._comment_repository.get_thread_page(
            task_id=query.task_id,
            project_id=query.project_id,
            limit=query.limit,
            offset=query.offset,
        )
