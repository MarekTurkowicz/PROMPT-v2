from dataclasses import dataclass
from decimal import Decimal

from app.shared.core.ports.api.unset import UNSET, Unset


@dataclass(frozen=True, slots=True)
class UpdateTaskTemplatesCommand:
    """The same change for every selected template; title and description differ per template."""

    organization_id: int
    funding_id: int
    task_template_ids: tuple[int, ...]
    priority: int | Unset = UNSET
    est_hours: Decimal | None | Unset = UNSET
    due_days: int | None | Unset = UNSET
