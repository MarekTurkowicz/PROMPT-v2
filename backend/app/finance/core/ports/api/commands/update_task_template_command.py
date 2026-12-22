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
    priority: int | Unset = UNSET
    est_hours: Decimal | None | Unset = UNSET
    due_days: int | None | Unset = UNSET
