from dataclasses import dataclass

from app.organization.core.domain.enums.member_status import MemberStatus
from app.shared.core.domain.constants import PAGE_OFFSET_MIN, PAGE_SIZE_DEFAULT


@dataclass(frozen=True, slots=True)
class GetOrganizationMemberListQuery:
    organization_id: int
    search: str | None = None
    status: MemberStatus | None = None
    limit: int = PAGE_SIZE_DEFAULT
    offset: int = PAGE_OFFSET_MIN
