from dataclasses import dataclass

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.notification.core.domain.entities.notification import Notification


@dataclass(frozen=True, slots=True)
class NotificationListItem:
    notification: Notification
    activity_log_entry: ActivityLog

    # The log entry says what happened, so it also names the message template.
    @property
    def template(self) -> str:
        return f"{self.activity_log_entry.entity_type.value}.{self.activity_log_entry.action.value}"


@dataclass(frozen=True, slots=True)
class NotificationListPage:
    items: tuple[NotificationListItem, ...]
    total: int
