from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetTaskDetailsQuery:
    organization_id: int
    task_id: int
