from dataclasses import dataclass
from decimal import Decimal

from app.shared.core.ports.api.unset import UNSET, Unset


@dataclass(frozen=True, slots=True)
class UpdateTaskTemplateCommand:
    organization_id: int
    funding_id: int
    task_template_id: int
    title: str | Unset = UNSET
    description: str | Unset = UNSET
    default_priority: int | Unset = UNSET
    default_est_hours: Decimal | None | Unset = UNSET
    default_due_days: int | None | Unset = UNSET
