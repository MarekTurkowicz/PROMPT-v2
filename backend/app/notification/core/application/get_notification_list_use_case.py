from app.access.core.application.authorizer import Authorizer
from app.access.core.application.logged_in_member import get_logged_in_member_id
from app.access.core.application.without_permission import without_permission
from app.notification.core.domain.constants import INBOX_MEMBER_STATUSES
from app.notification.core.domain.notification_list import NotificationListItem
from app.notification.core.ports.api.get_notification_list_port import GetNotificationListPort
from app.notification.core.ports.api.queries.get_notification_list_query import (
    GetNotificationListQuery,
)
from app.notification.core.ports.spi.db.repositories.notification_port import NotificationPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetNotificationListUseCase(GetNotificationListPort):
    def __init__(
        self,
        notification_repository: NotificationPort,
        member_repository: OrganizationMemberPort,
        authorizer: Authorizer,
    ) -> None:
        self._notification_repository = notification_repository
        self._member_repository = member_repository
        self._authorizer = authorizer

    @without_permission("A member uses only their own notifications.")
    def execute(self, actor: Actor, query: GetNotificationListQuery) -> EntityListPage[NotificationListItem]:
        member_id = get_logged_in_member_id(
            self._member_repository, self._authorizer, query.organization_id, actor, INBOX_MEMBER_STATUSES
        )
        return self._notification_repository.get_notifications_list(member_id, query.limit, query.offset)
