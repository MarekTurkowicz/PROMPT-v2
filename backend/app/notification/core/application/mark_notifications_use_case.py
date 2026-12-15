from datetime import UTC, datetime

from app.notification.core.application.logged_in_member import get_logged_in_member_id
from app.notification.core.domain.enums.notification_action_enum import NotificationActionEnum
from app.notification.core.ports.api.commands.mark_notifications_command import (
    MarkNotificationsCommand,
)
from app.notification.core.ports.api.mark_notifications_port import MarkNotificationsPort
from app.notification.core.ports.spi.db.repositories.notification_port import NotificationPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.domain.exceptions import InvalidValueError
from app.shared.core.ports.api.actor import Actor


class MarkNotificationsUseCase(MarkNotificationsPort):
    def __init__(
        self, notification_repository: NotificationPort, member_repository: OrganizationMemberPort
    ) -> None:
        self._notification_repository = notification_repository
        self._member_repository = member_repository

    # Returns the ids that are now in the new state; other members' or unknown ids are skipped.
    def execute(self, actor: Actor, command: MarkNotificationsCommand) -> list[int]:
        member_id = get_logged_in_member_id(self._member_repository, command.organization_id, actor)
        ids = command.notification_ids
        match command.action:
            case NotificationActionEnum.READ:
                return self._notification_repository.mark_notifications_as_read(
                    member_id, ids, datetime.now(UTC)
                )
            case NotificationActionEnum.UNREAD:
                return self._notification_repository.mark_notifications_as_unread(member_id, ids)
            case _:
                raise InvalidValueError("action", command.action.value, "Use read or unread.")
