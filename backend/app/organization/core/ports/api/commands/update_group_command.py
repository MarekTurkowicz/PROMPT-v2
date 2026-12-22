from dataclasses import dataclass

from app.shared.core.ports.api.unset import UNSET, Unset


@dataclass(frozen=True, slots=True)
class UpdateGroupCommand:
    organization_id: int
    group_id: int
    name: str | Unset = UNSET
    description: str | None | Unset = UNSET
    parent_id: int | None | Unset = UNSET
