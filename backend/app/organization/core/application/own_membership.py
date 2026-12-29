from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.exceptions import InvitationNotFoundError
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.organization.core.ports.spi.db.repositories.organization_port import OrganizationPort


def get_own_membership(
    organization_repository: OrganizationPort,
    member_repository: OrganizationMemberPort,
    organization_id: int,
    user_id: int,
) -> OrganizationMember:
    member = member_repository.get_member_by_user_id(organization_id, user_id)
    organization = None if member is None else organization_repository.get_by_id(organization_id)
    if member is None or organization is None or not organization.is_active:
        raise InvitationNotFoundError(organization_id)
    return member
