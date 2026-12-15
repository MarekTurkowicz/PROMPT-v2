from dataclasses import dataclass

from app.notification.core.domain.enums.notification_state_enum import NotificationStateEnum


@dataclass(frozen=True, slots=True)
class MarkAllNotificationsCommand:
    organization_id: int
    state: NotificationStateEnum
