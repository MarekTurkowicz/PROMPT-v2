from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.activity.core.ports.spi.db.repositories.activity_log_port import ActivityLogPort
from app.annotation.core.domain.entities.comment import Comment
from app.notification.core.ports.api.create_notification_port import CreateNotificationPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)


class CommentActivityRecorder:
    """Logs a saved comment and notifies the mentioned members about that log entry."""

    def __init__(
        self,
        activity_log_repository: ActivityLogPort,
        member_repository: OrganizationMemberPort,
        create_notification: CreateNotificationPort,
    ) -> None:
        self._activity_log_repository = activity_log_repository
        self._member_repository = member_repository
        self._create_notification = create_notification

    def record(
        self,
        organization_id: int,
        comment: Comment,
        action: ActivityAction,
        mentioned_member_ids: frozenset[int],
    ) -> None:
        if comment.id is None:
            raise ValueError("The comment must be saved before logging it.")
        entry = self._activity_log_repository.create_log_entry(
            ActivityLog(
                id=None,
                organization_id=organization_id,
                actor_id=comment.author_id,
                entity_type=EntityType.COMMENT,
                entity_id=comment.id,
                action=action,
            )
        )
        if not mentioned_member_ids:
            return

        # The frontend needs the commented object to link to the comment.
        params = (
            {"task_id": str(comment.task_id)}
            if comment.task_id is not None
            else {"project_id": str(comment.project_id)}
        )
        recipient_ids = self._member_repository.get_active_member_ids(organization_id, mentioned_member_ids)
        for recipient_id in sorted(recipient_ids):
            self._create_notification.execute(entry, recipient_id, params)
