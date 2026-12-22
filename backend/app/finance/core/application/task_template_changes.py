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
    priority: int | Unset,
    est_hours: Decimal | None | Unset,
    due_days: int | None | Unset,
) -> TaskTemplate:
    """Builds the changed template from the sent values only; the entity and value objects check them."""
    new_est_hours = template.est_hours
    if is_not_unset(est_hours):
        new_est_hours = None if est_hours is None else EstimatedHours(est_hours)
    new_due_days = template.due_days
    if is_not_unset(due_days):
        new_due_days = None if due_days is None else DueDays(due_days)
    return replace(
        template,
        title=title if is_not_unset(title) else template.title,
        description=description if is_not_unset(description) else template.description,
        priority=(Priority(priority) if is_not_unset(priority) else template.priority),
        est_hours=new_est_hours,
        due_days=new_due_days,
    )


def check_task_template_defaults(
    *,
    priority: int | Unset,
    est_hours: Decimal | None | Unset,
    due_days: int | None | Unset,
) -> None:
    """Checks the sent defaults alone, so a bulk change rejects a bad value even if no template is found."""
    if is_not_unset(priority):
        Priority(priority)
    if is_not_unset(est_hours) and est_hours is not None:
        EstimatedHours(est_hours)
    if is_not_unset(due_days) and due_days is not None:
        DueDays(due_days)
