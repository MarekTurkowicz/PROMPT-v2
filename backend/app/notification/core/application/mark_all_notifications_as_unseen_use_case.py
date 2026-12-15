from app.notification.core.application.logged_in_member import get_logged_in_member_id
from app.notification.core.ports.api.mark_all_notifications_as_unseen_port import (
    MarkAllNotificationsAsUnseenPort,
)
from app.notification.core.ports.spi.db.repositories.notification_port import NotificationPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class MarkAllNotificationsAsUnseenUseCase(MarkAllNotificationsAsUnseenPort):
    def __init__(
        self, notification_repository: NotificationPort, member_repository: OrganizationMemberPort
    ) -> None:
        self._notification_repository = notification_repository
        self._member_repository = member_repository

    # Undoes an accidental opening; read notifications stay seen.
    def execute(self, actor: Actor, organization_id: int) -> None:
        member_id = get_logged_in_member_id(self._member_repository, organization_id, actor)
        self._notification_repository.mark_all_notifications_as_unseen(member_id)
