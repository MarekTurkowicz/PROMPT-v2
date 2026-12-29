from typing import Protocol

from app.notification.core.ports.api.queries.get_unread_notification_count_query import (
    GetUnreadNotificationCountQuery,
)
from app.shared.core.ports.api.actor import Actor


class GetUnreadNotificationCountPort(Protocol):
    def execute(self, actor: Actor, query: GetUnreadNotificationCountQuery) -> int: ...
