from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetTaskStatusListQuery:
    organization_id: int
