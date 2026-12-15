from dataclasses import dataclass

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.notification.core.domain.entities.notification import Notification


@dataclass(frozen=True, slots=True)
class NotificationListItem:
    notification: Notification
    activity_log_entry: ActivityLog


@dataclass(frozen=True, slots=True)
class NotificationListPage:
    items: tuple[NotificationListItem, ...]
    total: int
