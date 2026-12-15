from typing import Protocol

from app.notification.core.domain.entities.notification import Notification
from app.notification.core.ports.api.commands.send_notification_command import (
    SendNotificationCommand,
)


class SendNotificationPort(Protocol):
    def execute(self, command: SendNotificationCommand) -> Notification | None: ...
