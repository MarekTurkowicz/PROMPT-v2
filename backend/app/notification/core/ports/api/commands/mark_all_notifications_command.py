from dataclasses import dataclass

from app.notification.core.domain.enums.notification_action_enum import NotificationActionEnum


@dataclass(frozen=True, slots=True)
class MarkAllNotificationsCommand:
    organization_id: int
    action: NotificationActionEnum
