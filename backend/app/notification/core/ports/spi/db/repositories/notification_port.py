from datetime import datetime
from typing import Protocol

from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.notification_list import NotificationListPage


class NotificationPort(Protocol):
    def create_notification(self, notification: Notification) -> Notification: ...

    def get_notifications_list(self, member_id: int, limit: int, offset: int) -> NotificationListPage: ...

    def get_unseen_notifications_count(self, member_id: int) -> int: ...

    def mark_all_notifications_as_seen(self, member_id: int, seen_at: datetime) -> int: ...

    def mark_all_notifications_as_unseen(self, member_id: int) -> int: ...
