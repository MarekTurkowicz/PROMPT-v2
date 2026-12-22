from collections.abc import Callable
from decimal import Decimal

import pytest

from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.exceptions import InvalidTaskTemplateTitleError
from app.finance.core.domain.value_objects.due_days import DueDays
from app.task.core.domain.constants import TASK_TITLE_MAX_LENGTH
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours

MakeTemplate = Callable[..., TaskTemplate]


def test_strips_title_and_keeps_defaults(make_task_template: MakeTemplate) -> None:
    template = make_task_template(title="  Final report  ")

    assert template.title == "Final report"
    assert template.description == ""
    assert template.default_est_hours is None
    assert template.default_due_days is None


def test_accepts_all_defaults_for_the_task(make_task_template: MakeTemplate) -> None:
    template = make_task_template(
        default_est_hours=EstimatedHours(Decimal("4.50")),
        default_due_days=DueDays(0),
    )

    assert template.default_est_hours == EstimatedHours(Decimal("4.50"))
    assert template.default_due_days == DueDays(0)


def test_accepts_title_at_task_title_limit(make_task_template: MakeTemplate) -> None:
    template = make_task_template(title="a" * TASK_TITLE_MAX_LENGTH)

    assert len(template.title) == TASK_TITLE_MAX_LENGTH


@pytest.mark.parametrize("title", ["", "   ", "a" * (TASK_TITLE_MAX_LENGTH + 1)])
def test_rejects_invalid_title(make_task_template: MakeTemplate, title: str) -> None:
    with pytest.raises(InvalidTaskTemplateTitleError) as error:
        make_task_template(title=title)

    assert error.value.code == "finance.invalid_task_template_title"
