from typing import Protocol

from app.notification.core.domain.notification_list import NotificationListPage
from app.notification.core.ports.api.queries.get_notification_list_query import (
    GetNotificationListQuery,
)
from app.shared.core.ports.api.actor import Actor


class GetNotificationListPort(Protocol):
    def execute(self, actor: Actor, query: GetNotificationListQuery) -> NotificationListPage: ...
