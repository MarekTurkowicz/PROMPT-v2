from app.notification.core.domain.exceptions import NotOrganizationMemberError
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor

# An invited member must be able to see the invitation notification.
ALLOWED_STATUSES = frozenset({MemberStatus.ACTIVE, MemberStatus.INVITED})


def get_logged_in_member_id(
    member_repository: OrganizationMemberPort, organization_id: int, actor: Actor
) -> int:
    member = member_repository.get_member_by_user_id(organization_id, actor.user_id)
    if member is None or member.id is None or member.status not in ALLOWED_STATUSES:
        raise NotOrganizationMemberError(actor.user_id, organization_id)
    return member.id
