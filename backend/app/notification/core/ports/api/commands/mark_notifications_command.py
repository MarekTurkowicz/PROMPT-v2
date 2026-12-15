from dataclasses import dataclass

from app.notification.core.domain.enums.notification_state_enum import NotificationStateEnum


@dataclass(frozen=True, slots=True)
class MarkNotificationsCommand:
    organization_id: int
    notification_ids: frozenset[int]
    state: NotificationStateEnum
