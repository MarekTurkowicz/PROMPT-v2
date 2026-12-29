from typing import Protocol

from app.notification.core.ports.api.commands.mark_all_notifications_as_read_command import (
    MarkAllNotificationsAsReadCommand,
)
from app.shared.core.ports.api.actor import Actor


class MarkAllNotificationsAsReadPort(Protocol):
    def execute(self, actor: Actor, command: MarkAllNotificationsAsReadCommand) -> int: ...
