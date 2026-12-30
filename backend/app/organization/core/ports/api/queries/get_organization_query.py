from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetOrganizationQuery:
    organization_id: int
