from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetUnreadNotificationCountQuery:
    organization_id: int
