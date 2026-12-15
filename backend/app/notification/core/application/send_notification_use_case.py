from app.notification.core.domain.entities.notification import Notification
from app.notification.core.ports.api.commands.send_notification_command import (
    SendNotificationCommand,
)
from app.notification.core.ports.api.send_notification_port import SendNotificationPort
from app.notification.core.ports.spi.db.repositories.notification_port import NotificationPort


class SendNotificationUseCase(SendNotificationPort):
    def __init__(self, notification_repository: NotificationPort) -> None:
        self._notification_repository = notification_repository

    # Called by other use cases after their own permission check, so it has no permission of its own.
    def execute(self, command: SendNotificationCommand) -> Notification | None:
        entry = command.activity_log_entry
        if entry.id is None:
            raise ValueError("The activity log entry must be saved before notifying about it.")
        # The author already knows what they did, so they never get their own notification.
        if command.recipient_id == entry.actor_id:
            return None
        return self._notification_repository.create_notification(
            Notification(
                id=None,
                activity_log_entry_id=entry.id,
                recipient_id=command.recipient_id,
                content=command.content,
            )
        )
