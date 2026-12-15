from collections.abc import Iterable, Mapping

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.enums.notification_reason_enum import NotificationReasonEnum
from app.notification.core.ports.spi.db.repositories.notification_port import NotificationPort


class NotificationService:
    def __init__(self, notification_repository: NotificationPort) -> None:
        self._notification_repository = notification_repository

    def send_notifications(
        self,
        entry: ActivityLog,
        recipient_ids: Iterable[int],
        reason: NotificationReasonEnum,
        content: Mapping[str, str],
    ) -> list[Notification]:
        if entry.id is None:
            raise ValueError("The activity log entry must be saved before notifying about it.")
        # The author already knows what they did, so they never get their own notification.
        recipients = sorted(
            {recipient_id for recipient_id in recipient_ids if recipient_id != entry.actor_id}
        )
        if not recipients:
            return []
        return self._notification_repository.create_many_notifications_in_one_query(
            [
                Notification(
                    id=None,
                    activity_log_entry_id=entry.id,
                    recipient_id=recipient_id,
                    reason=reason,
                    content=content,
                )
                for recipient_id in recipients
            ]
        )
