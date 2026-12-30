from dataclasses import dataclass

from app.shared.core.ports.api.unset import UNSET, Unset


@dataclass(frozen=True, slots=True)
class UpdateTaskStatusCommand:
    """The category cannot change: it would reopen finished tasks or finish open ones."""

    organization_id: int
    status_id: int
    name: str | Unset = UNSET
    color: str | Unset = UNSET
    is_default: bool | Unset = UNSET
    is_active: bool | Unset = UNSET
