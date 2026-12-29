from typing import Protocol

from app.organization.core.domain.entities.organization_member import (
    OrganizationMember,
)
from app.organization.core.ports.api.commands.decline_invitation_command import (
    DeclineInvitationCommand,
)
from app.shared.core.ports.api.actor import Actor


class DeclineInvitationPort(Protocol):
    def execute(self, actor: Actor, command: DeclineInvitationCommand) -> OrganizationMember: ...
