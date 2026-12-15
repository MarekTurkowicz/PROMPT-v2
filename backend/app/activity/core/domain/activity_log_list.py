from dataclasses import dataclass

from app.activity.core.domain.entities.activity_log import ActivityLog


@dataclass(frozen=True, slots=True)
class ActivityLogListPage:
    items: tuple[ActivityLog, ...]
    total: int
