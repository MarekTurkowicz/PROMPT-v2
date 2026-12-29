from typing import Protocol

from app.administration.core.ports.api.commands.set_organization_active_command import (
    SetOrganizationActiveCommand,
)
from app.organization.core.domain.entities.organization import Organization
from app.shared.core.ports.api.actor import Actor


class SetOrganizationActivePort(Protocol):
    def execute(self, actor: Actor, command: SetOrganizationActiveCommand) -> Organization: ...
