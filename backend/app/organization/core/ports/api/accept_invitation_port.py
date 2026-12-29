from typing import Protocol

from app.organization.core.domain.entities.organization_member import (
    OrganizationMember,
)
from app.organization.core.ports.api.commands.accept_invitation_command import (
    AcceptInvitationCommand,
)
from app.shared.core.ports.api.actor import Actor


class AcceptInvitationPort(Protocol):
    def execute(self, actor: Actor, command: AcceptInvitationCommand) -> OrganizationMember: ...
