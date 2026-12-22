from typing import Protocol

from app.notification.core.ports.api.queries.get_unseen_notification_count_query import (
    GetUnseenNotificationCountQuery,
)
from app.shared.core.ports.api.actor import Actor


class GetUnseenNotificationCountPort(Protocol):
    def execute(self, actor: Actor, query: GetUnseenNotificationCountQuery) -> int: ...
