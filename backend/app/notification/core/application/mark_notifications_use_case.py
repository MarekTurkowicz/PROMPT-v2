from datetime import UTC, datetime

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.logged_in_member import get_logged_in_member_id
from app.access.core.application.without_permission import without_permission
from app.notification.core.domain.constants import INBOX_MEMBER_STATUSES
from app.notification.core.domain.enums.notification_action_enum import NotificationActionEnum
from app.notification.core.ports.api.commands.mark_notifications_command import (
    MarkNotificationsCommand,
)
from app.notification.core.ports.api.mark_notifications_port import MarkNotificationsPort
from app.notification.core.ports.spi.db.repositories.notification_port import NotificationPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


class MarkNotificationsUseCase(MarkNotificationsPort):
    def __init__(
        self,
        notification_repository: NotificationPort,
        member_repository: OrganizationMemberPort,
        authorizer: Authorizer,
    ) -> None:
        self._notification_repository = notification_repository
        self._member_repository = member_repository
        self._authorizer = authorizer

    # Returns the ids that are now in the new state; other members' or unknown ids are skipped.
    @without_permission("A member uses only their own notifications.")
    def execute(self, actor: Actor, command: MarkNotificationsCommand) -> list[int]:
        member_id = get_logged_in_member_id(
            self._member_repository, self._authorizer, command.organization_id, actor, INBOX_MEMBER_STATUSES
        )
        ids = command.notification_ids
        match command.action:
            case NotificationActionEnum.READ:
                return self._notification_repository.mark_notifications_as_read(
                    member_id, ids, datetime.now(UTC)
                )
            case NotificationActionEnum.UNREAD:
                return self._notification_repository.mark_notifications_as_unread(member_id, ids)
