from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CreateGroupCommand:
    organization_id: int
    name: str
    description: str | None = None
    parent_id: int | None = None
