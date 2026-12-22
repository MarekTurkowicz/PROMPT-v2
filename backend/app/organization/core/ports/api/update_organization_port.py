from typing import Protocol

from app.organization.core.domain.entities.organization import Organization
from app.organization.core.ports.api.commands.update_organization_command import (
    UpdateOrganizationCommand,
)
from app.shared.core.ports.api.actor import Actor


class UpdateOrganizationPort(Protocol):
    def execute(self, actor: Actor, command: UpdateOrganizationCommand) -> Organization: ...
