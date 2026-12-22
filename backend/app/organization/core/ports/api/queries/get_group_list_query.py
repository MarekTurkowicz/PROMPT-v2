from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetGroupListQuery:
    organization_id: int
