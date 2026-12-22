from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DeleteGroupCommand:
    organization_id: int
    group_id: int
