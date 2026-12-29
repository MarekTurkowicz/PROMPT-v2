from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MarkAllNotificationsAsReadCommand:
    organization_id: int
