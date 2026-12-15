from collections.abc import Mapping
from dataclasses import dataclass

from app.activity.core.domain.entities.activity_log import ActivityLog


@dataclass(frozen=True, slots=True)
class SendNotificationCommand:
    activity_log_entry: ActivityLog
    recipient_id: int
    content: Mapping[str, str]
