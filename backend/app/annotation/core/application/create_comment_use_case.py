from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.annotation.core.application.comment_activity_recorder import CommentActivityRecorder
from app.annotation.core.application.comment_target_checker import CommentTargetChecker
from app.annotation.core.domain.constants import THREAD_REPLIES_MAX_COUNT
from app.annotation.core.domain.entities.comment import Comment
from app.annotation.core.domain.exceptions import (
    CommentAuthorNotMemberError,
    InvalidParentCommentError,
    ThreadRepliesLimitReachedError,
)
from app.annotation.core.domain.value_objects.comment_content import CommentContent
from app.annotation.core.ports.api.commands.create_comment_command import CreateCommentCommand
from app.annotation.core.ports.api.create_comment_port import CreateCommentPort
from app.annotation.core.ports.spi.db.repositories.comment_port import CommentPort
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class CreateCommentUseCase(CreateCommentPort):
    def __init__(
        self,
        comment_repository: CommentPort,
        member_repository: OrganizationMemberPort,
        target_checker: CommentTargetChecker,
        activity_recorder: CommentActivityRecorder,
        authorizer: Authorizer,
    ) -> None:
        self._comment_repository = comment_repository
        self._member_repository = member_repository
        self._target_checker = target_checker
        self._activity_recorder = activity_recorder
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.CREATE_COMMENT)
    def execute(self, actor: Actor, command: CreateCommentCommand) -> Comment:
        self._target_checker.check(command.organization_id, command.task_id, command.project_id)

        # A superuser passes the permission check without being a member, but the author must be one.
        author = self._member_repository.get_member_by_user_id(command.organization_id, actor.user_id)
        if author is None or author.id is None or author.status is not MemberStatus.ACTIVE:
            raise CommentAuthorNotMemberError(actor.user_id, command.organization_id)

        if command.parent_id is not None:
            self._check_parent(command.parent_id, command)

        comment = self._comment_repository.create_obj(
            Comment(
                id=None,
                author_id=author.id,
                content=CommentContent(command.content),
                task_id=command.task_id,
                project_id=command.project_id,
                parent_id=command.parent_id,
            )
        )
        self._activity_recorder.record(
            command.organization_id,
            comment,
            ActivityAction.CREATED,
            comment.content.mentioned_member_ids,
        )
        return comment

    def _check_parent(self, parent_id: int, command: CreateCommentCommand) -> None:
        parent = self._comment_repository.get_by_id(command.organization_id, parent_id)
        if parent is None or not parent.can_be_replied_in(command.task_id, command.project_id):
            raise InvalidParentCommentError(
                parent_id,
                "must be a comment that starts a thread of the same task or project.",
            )
        if self._comment_repository.count_replies(parent_id) >= THREAD_REPLIES_MAX_COUNT:
            raise ThreadRepliesLimitReachedError(parent_id, THREAD_REPLIES_MAX_COUNT)
