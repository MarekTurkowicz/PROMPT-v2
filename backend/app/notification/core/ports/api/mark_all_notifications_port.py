from typing import Protocol

from app.notification.core.ports.api.commands.mark_all_notifications_command import (
    MarkAllNotificationsCommand,
)
from app.shared.core.ports.api.actor import Actor


class MarkAllNotificationsPort(Protocol):
    def execute(self, actor: Actor, command: MarkAllNotificationsCommand) -> list[int]: ...
