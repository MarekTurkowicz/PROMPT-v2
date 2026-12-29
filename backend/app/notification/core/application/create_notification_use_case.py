from collections.abc import Mapping

from app.access.core.application.without_permission import without_permission
from app.activity.core.domain.entities.activity_log import ActivityLog
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.ports.api.create_notification_port import CreateNotificationPort
from app.notification.core.ports.spi.db.repositories.notification_port import NotificationPort


class CreateNotificationUseCase(CreateNotificationPort):
    def __init__(self, notification_repository: NotificationPort) -> None:
        self._notification_repository = notification_repository

    @without_permission("Other use cases call it after their own permission check.")
    def execute(
        self, entry: ActivityLog, recipient_id: int, params: Mapping[str, str]
    ) -> Notification | None:
        if entry.id is None:
            raise ValueError("The activity log entry must be saved before notifying about it.")
        # The author already knows what they did, so they never get their own notification.
        if recipient_id == entry.actor_id:
            return None
        return self._notification_repository.create_notification(
            Notification(id=None, activity_log_entry_id=entry.id, recipient_id=recipient_id, content=params)
        )
