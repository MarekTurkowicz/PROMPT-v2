from app.notification.core.application.logged_in_member import get_logged_in_member_id
from app.notification.core.domain.exceptions import NotificationNotFoundError
from app.notification.core.ports.api.mark_notification_as_unread_port import MarkNotificationAsUnreadPort
from app.notification.core.ports.spi.db.repositories.notification_port import NotificationPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class MarkNotificationAsUnreadUseCase(MarkNotificationAsUnreadPort):
    def __init__(
        self, notification_repository: NotificationPort, member_repository: OrganizationMemberPort
    ) -> None:
        self._notification_repository = notification_repository
        self._member_repository = member_repository

    def execute(self, actor: Actor, organization_id: int, notification_id: int) -> None:
        member_id = get_logged_in_member_id(self._member_repository, organization_id, actor)
        if not self._notification_repository.mark_notification_as_unread(member_id, notification_id):
            raise NotificationNotFoundError(notification_id)
