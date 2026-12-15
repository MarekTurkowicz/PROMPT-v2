from typing import Protocol

from app.shared.core.ports.api.actor import Actor


class MarkAllNotificationsAsSeenPort(Protocol):
    def execute(self, actor: Actor, organization_id: int) -> None: ...
