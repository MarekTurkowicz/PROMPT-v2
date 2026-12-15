from typing import Protocol

from app.notification.core.domain.entities.notification import Notification


class NotificationPort(Protocol):
    def create_notification(self, notification: Notification) -> Notification: ...
