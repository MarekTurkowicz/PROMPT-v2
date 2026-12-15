from dataclasses import dataclass

from app.notification.core.domain.enums.notification_action_enum import NotificationActionEnum


@dataclass(frozen=True, slots=True)
class MarkNotificationsCommand:
    organization_id: int
    notification_ids: frozenset[int]
    action: NotificationActionEnum
