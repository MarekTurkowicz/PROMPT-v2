from datetime import datetime
from typing import Protocol

from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.notification_list import NotificationListItem
from app.shared.core.domain.entity_list_page import EntityListPage


class NotificationPort(Protocol):
    def create_notification(self, notification: Notification) -> Notification: ...

    def get_notifications_list(
        self, member_id: int, limit: int, offset: int
    ) -> EntityListPage[NotificationListItem]: ...

    def get_unread_notifications_count(self, member_id: int) -> int: ...

    def mark_notifications_as_read(
        self, member_id: int, notification_ids: frozenset[int], read_at: datetime
    ) -> list[int]: ...

    def mark_notifications_as_unread(self, member_id: int, notification_ids: frozenset[int]) -> list[int]: ...

    def mark_all_notifications_as_read(self, member_id: int, read_at: datetime) -> int: ...
