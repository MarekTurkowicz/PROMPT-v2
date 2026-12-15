from typing import Protocol

from app.shared.core.ports.api.actor import Actor


class MarkNotificationAsUnreadPort(Protocol):
    def execute(self, actor: Actor, organization_id: int, notification_id: int) -> None: ...
