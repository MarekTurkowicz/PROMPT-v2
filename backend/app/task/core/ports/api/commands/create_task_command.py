from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.task.core.domain.constants import PRIORITY_DEFAULT


@dataclass(frozen=True, slots=True)
class CreateTaskCommand:
    organization_id: int
    project_id: int
    title: str
    description: str = ""
    priority: int = PRIORITY_DEFAULT
    status_id: int | None = None
    parent_id: int | None = None
    start_date: date | None = None
    due_date: date | None = None
    est_hours: Decimal | None = None
