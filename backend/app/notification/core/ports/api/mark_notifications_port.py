from typing import Protocol

from app.notification.core.ports.api.commands.mark_notifications_command import (
    MarkNotificationsCommand,
)
from app.shared.core.ports.api.actor import Actor


class MarkNotificationsPort(Protocol):
    def execute(self, actor: Actor, command: MarkNotificationsCommand) -> list[int]: ...
