from typing import Protocol

from app.notification.core.domain.notification_list import NotificationListItem
from app.notification.core.ports.api.queries.get_notification_list_query import (
    GetNotificationListQuery,
)
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetNotificationListPort(Protocol):
    def execute(
        self, actor: Actor, query: GetNotificationListQuery
    ) -> EntityListPage[NotificationListItem]: ...
