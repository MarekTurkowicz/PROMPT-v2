from collections.abc import Mapping
from typing import Protocol

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.notification.core.domain.entities.notification import Notification


class CreateNotificationPort(Protocol):
    def execute(
        self, entry: ActivityLog, recipient_id: int, params: Mapping[str, str]
    ) -> Notification | None: ...
