from typing import Protocol

from app.organization.core.domain.entities.organization_member import (
    OrganizationMember,
)
from app.organization.core.ports.api.commands.send_organization_invitation_command import (
    SendOrganizationInvitationCommand,
)
from app.shared.core.ports.api.actor import Actor


class SendOrganizationInvitationPort(Protocol):
    def execute(self, actor: Actor, command: SendOrganizationInvitationCommand) -> OrganizationMember: ...
