from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetOrganizationMemberQuery:
    organization_id: int
    member_id: int
