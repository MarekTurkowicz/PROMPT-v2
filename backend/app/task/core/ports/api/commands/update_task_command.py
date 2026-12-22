from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.shared.core.ports.api.unset import UNSET, Unset


@dataclass(frozen=True, slots=True)
class UpdateTaskCommand:
    organization_id: int
    task_id: int
    title: str | Unset = UNSET
    description: str | Unset = UNSET
    priority: int | Unset = UNSET
    status_id: int | Unset = UNSET
    parent_id: int | None | Unset = UNSET
    start_date: date | None | Unset = UNSET
    due_date: date | None | Unset = UNSET
    est_hours: Decimal | None | Unset = UNSET
