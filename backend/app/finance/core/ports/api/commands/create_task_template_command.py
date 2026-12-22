from dataclasses import dataclass
from decimal import Decimal

from app.finance.core.domain.constants import TASK_TEMPLATE_DEFAULT_PRIORITY


@dataclass(frozen=True, slots=True)
class CreateTaskTemplateCommand:
    organization_id: int
    funding_id: int
    title: str
    default_priority: int = TASK_TEMPLATE_DEFAULT_PRIORITY
    description: str = ""
    default_est_hours: Decimal | None = None
    default_due_days: int | None = None
