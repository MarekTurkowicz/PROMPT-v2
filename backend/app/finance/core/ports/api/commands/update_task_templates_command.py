from dataclasses import dataclass
from decimal import Decimal

from app.shared.core.ports.api.unset import UNSET, Unset


@dataclass(frozen=True, slots=True)
class UpdateTaskTemplatesCommand:
    """The same change for every selected template; title and description differ per template."""

    organization_id: int
    funding_id: int
    task_template_ids: tuple[int, ...]
    default_priority: int | Unset = UNSET
    default_est_hours: Decimal | None | Unset = UNSET
    default_due_days: int | None | Unset = UNSET
