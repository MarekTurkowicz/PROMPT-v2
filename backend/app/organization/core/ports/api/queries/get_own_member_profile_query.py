from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetOwnMemberProfileQuery:
    organization_id: int
