from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from types import MappingProxyType

from app.notification.core.domain.constants import NOTIFICATION_RETENTION_DAYS
from app.notification.core.domain.enums.notification_reason_enum import NotificationReasonEnum


@dataclass(frozen=True, slots=True)
class Notification:
    id: int | None
    activity_log_entry_id: int
    recipient_id: int
    reason: NotificationReasonEnum
    content: Mapping[str, str] = field(default_factory=dict)
    seen_at: datetime | None = None
    read_at: datetime | None = None
    created_at: datetime | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "content", MappingProxyType(dict(self.content)))

    @property
    def is_seen(self) -> bool:
        return self.seen_at is not None

    @property
    def is_read(self) -> bool:
        return self.read_at is not None

    @staticmethod
    def deletable_before(now: datetime) -> datetime:
        return now - timedelta(days=NOTIFICATION_RETENTION_DAYS)
