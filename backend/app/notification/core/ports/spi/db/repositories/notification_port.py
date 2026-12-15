from collections.abc import Sequence
from typing import Protocol

from app.notification.core.domain.entities.notification import Notification


class NotificationPort(Protocol):
    def create_many_notifications_in_one_query(
        self, notifications: Sequence[Notification]
    ) -> list[Notification]: ...
