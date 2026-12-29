from datetime import UTC, datetime

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.logged_in_member import get_logged_in_member_id
from app.access.core.application.without_permission import without_permission
from app.notification.core.domain.constants import INBOX_MEMBER_STATUSES
from app.notification.core.ports.api.commands.mark_all_notifications_as_read_command import (
    MarkAllNotificationsAsReadCommand,
)
from app.notification.core.ports.api.mark_all_notifications_as_read_port import MarkAllNotificationsAsReadPort
from app.notification.core.ports.spi.db.repositories.notification_port import NotificationPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class MarkAllNotificationsAsReadUseCase(MarkAllNotificationsAsReadPort):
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
    def execute(self, actor: Actor, command: MarkAllNotificationsAsReadCommand) -> int:
        member_id = get_logged_in_member_id(
            self._member_repository, self._authorizer, command.organization_id, actor, INBOX_MEMBER_STATUSES
        )
        return self._notification_repository.mark_all_notifications_as_read(member_id, datetime.now(UTC))
