from datetime import UTC, datetime

from app.access.core.application.self_service import self_service
from app.organization.core.application.own_membership import get_own_membership
from app.organization.core.domain.entities.organization_member import (
    OrganizationMember,
)
from app.organization.core.ports.api.accept_invitation_port import AcceptInvitationPort
from app.organization.core.ports.api.commands.accept_invitation_command import (
    AcceptInvitationCommand,
)
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.shared.core.ports.api.actor import Actor


class AcceptInvitationUseCase(AcceptInvitationPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        member_repository: OrganizationMemberPort,
    ) -> None:
        self._organization_repository = organization_repository
        self._member_repository = member_repository

    @self_service
    def execute(self, actor: Actor, command: AcceptInvitationCommand) -> OrganizationMember:
        member = get_own_membership(
            self._organization_repository,
            self._member_repository,
            command.organization_id,
            actor.user_id,
        )
        answered = member.accept_invitation(datetime.now(UTC))
        self._member_repository.update_status(answered)
        return answered
