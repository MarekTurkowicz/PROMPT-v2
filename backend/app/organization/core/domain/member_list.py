from dataclasses import dataclass

from app.organization.core.domain.entities.organization_member import OrganizationMember


@dataclass(frozen=True, slots=True)
class MemberListItem:
    member: OrganizationMember
    first_name: str
    last_name: str
    account_email: str
