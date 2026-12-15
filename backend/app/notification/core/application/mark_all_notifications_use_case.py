from datetime import UTC, datetime

from app.notification.core.application.logged_in_member import get_logged_in_member_id
from app.notification.core.domain.enums.notification_action_enum import NotificationActionEnum
from app.notification.core.ports.api.commands.mark_all_notifications_command import (
    MarkAllNotificationsCommand,
)
from app.notification.core.ports.api.mark_all_notifications_port import MarkAllNotificationsPort
from app.notification.core.ports.spi.db.repositories.notification_port import NotificationPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.domain.exceptions import InvalidValueError
from app.shared.core.ports.api.actor import Actor


class MarkAllNotificationsUseCase(MarkAllNotificationsPort):
    def __init__(
        self, notification_repository: NotificationPort, member_repository: OrganizationMemberPort
    ) -> None:
        self._notification_repository = notification_repository
        self._member_repository = member_repository

    # Returns the ids that changed. Seen clears the bell when the list opens; unseen undoes it
    # only for unread notifications.
    def execute(self, actor: Actor, command: MarkAllNotificationsCommand) -> list[int]:
        member_id = get_logged_in_member_id(self._member_repository, command.organization_id, actor)
        now = datetime.now(UTC)
        match command.action:
            case NotificationActionEnum.SEEN:
                return self._notification_repository.mark_all_notifications_as_seen(member_id, now)
            case NotificationActionEnum.UNSEEN:
                return self._notification_repository.mark_all_notifications_as_unseen(member_id)
            case NotificationActionEnum.READ:
                return self._notification_repository.mark_all_notifications_as_read(member_id, now)
            case _:
                raise InvalidValueError("action", command.action.value, "Use seen, unseen or read.")
