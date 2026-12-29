from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.exceptions import NotOrganizationMemberError
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.ports.api.actor import Actor


def get_logged_in_member_id(
    member_repository: OrganizationMemberPort,
    authorizer: Authorizer,
    organization_id: int,
    actor: Actor,
    allowed_statuses: frozenset[MemberStatus],
) -> int:
    member = member_repository.get_member_by_user_id(organization_id, actor.user_id)
    if member is None or member.id is None or member.status not in allowed_statuses:
        raise NotOrganizationMemberError(actor.user_id, organization_id)
    authorizer.check_organization_not_blocked(actor, organization_id)
    return member.id
