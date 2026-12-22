from dataclasses import replace
from decimal import Decimal

from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.value_objects.due_days import DueDays
from app.shared.core.ports.api.unset import Unset
from app.shared.core.utils import is_not_unset
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority


def apply_task_template_changes(
    template: TaskTemplate,
    *,
    title: str | Unset,
    description: str | Unset,
    default_priority: int | Unset,
    default_est_hours: Decimal | None | Unset,
    default_due_days: int | None | Unset,
) -> TaskTemplate:
    """Builds the changed template from the sent values only; the entity and value objects check them."""
    est_hours = template.default_est_hours
    if is_not_unset(default_est_hours):
        est_hours = None if default_est_hours is None else EstimatedHours(default_est_hours)
    due_days = template.default_due_days
    if is_not_unset(default_due_days):
        due_days = None if default_due_days is None else DueDays(default_due_days)
    return replace(
        template,
        title=title if is_not_unset(title) else template.title,
        description=description if is_not_unset(description) else template.description,
        default_priority=(
            Priority(default_priority) if is_not_unset(default_priority) else template.default_priority
        ),
        default_est_hours=est_hours,
        default_due_days=due_days,
    )


def check_task_template_defaults(
    *,
    default_priority: int | Unset,
    default_est_hours: Decimal | None | Unset,
    default_due_days: int | None | Unset,
) -> None:
    """Checks the sent defaults alone, so a bulk change rejects a bad value even if no template is found."""
    if is_not_unset(default_priority):
        Priority(default_priority)
    if is_not_unset(default_est_hours) and default_est_hours is not None:
        EstimatedHours(default_est_hours)
    if is_not_unset(default_due_days) and default_due_days is not None:
        DueDays(default_due_days)
