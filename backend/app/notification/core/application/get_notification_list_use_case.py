from app.notification.core.domain.exceptions import NotOrganizationMemberError
from app.notification.core.domain.notification_list import NotificationListPage
from app.notification.core.ports.api.get_notification_list_port import GetNotificationListPort
from app.notification.core.ports.api.queries.get_notification_list_query import (
    GetNotificationListQuery,
)
from app.notification.core.ports.spi.db.repositories.notification_port import NotificationPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class GetNotificationListUseCase(GetNotificationListPort):
    def __init__(
        self, notification_repository: NotificationPort, member_repository: OrganizationMemberPort
    ) -> None:
        self._notification_repository = notification_repository
        self._member_repository = member_repository

    # A member reads only their own notifications, so being logged in is enough.
    def execute(self, actor: Actor, query: GetNotificationListQuery) -> NotificationListPage:
        member = self._member_repository.get_member_by_user_id(query.organization_id, actor.user_id)
        if member is None or member.id is None:
            raise NotOrganizationMemberError(actor.user_id, query.organization_id)
        return self._notification_repository.get_notifications_list(member.id, query.limit, query.offset)
