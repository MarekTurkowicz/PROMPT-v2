from app.access.core.application.without_permission import without_permission
from app.organization.core.application.own_membership import get_own_membership
from app.organization.core.domain.entities.organization_member import (
    OrganizationMember,
)
from app.organization.core.ports.api.commands.decline_invitation_command import (
    DeclineInvitationCommand,
)
from app.organization.core.ports.api.decline_invitation_port import DeclineInvitationPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.shared.core.ports.api.actor import Actor


class DeclineInvitationUseCase(DeclineInvitationPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        member_repository: OrganizationMemberPort,
    ) -> None:
        self._organization_repository = organization_repository
        self._member_repository = member_repository

    @without_permission("An invited user answers only their own invitation.")
    def execute(self, actor: Actor, command: DeclineInvitationCommand) -> OrganizationMember:
        member = get_own_membership(
            self._organization_repository,
            self._member_repository,
            command.organization_id,
            actor.user_id,
        )
        answered = member.decline_invitation()
        self._member_repository.update_status(answered)
        return answered
