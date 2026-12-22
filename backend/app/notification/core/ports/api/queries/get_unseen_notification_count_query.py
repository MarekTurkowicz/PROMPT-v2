from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetUnseenNotificationCountQuery:
    organization_id: int
