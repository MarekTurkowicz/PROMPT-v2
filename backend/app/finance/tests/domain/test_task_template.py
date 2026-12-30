from collections.abc import Callable
from decimal import Decimal

import pytest

from app.finance.core.domain.constants import DUE_DAYS_MAX
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.exceptions import (
    InvalidDueDaysError,
    InvalidTaskTemplateDescriptionError,
    InvalidTaskTemplateTitleError,
)
from app.finance.core.domain.value_objects.due_days import DueDays
from app.task.core.domain.constants import TASK_DESCRIPTION_MAX_LENGTH, TASK_TITLE_MAX_LENGTH
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours

MakeTemplate = Callable[..., TaskTemplate]


def test_strips_title_and_keeps_defaults(make_task_template: MakeTemplate) -> None:
    template = make_task_template(title="  Final report  ")

    assert template.title == "Final report"
    assert template.description == ""
    assert template.est_hours is None
    assert template.due_days is None


def test_accepts_all_defaults_for_the_task(make_task_template: MakeTemplate) -> None:
    template = make_task_template(
        est_hours=EstimatedHours(Decimal("4.50")),
        due_days=DueDays(0),
    )

    assert template.est_hours == EstimatedHours(Decimal("4.50"))
    assert template.due_days == DueDays(0)


def test_accepts_title_at_task_title_limit(make_task_template: MakeTemplate) -> None:
    template = make_task_template(title="a" * TASK_TITLE_MAX_LENGTH)

    assert len(template.title) == TASK_TITLE_MAX_LENGTH


@pytest.mark.parametrize("title", ["", "   ", "a" * (TASK_TITLE_MAX_LENGTH + 1)])
def test_rejects_invalid_title(make_task_template: MakeTemplate, title: str) -> None:
    with pytest.raises(InvalidTaskTemplateTitleError) as error:
        make_task_template(title=title)

    assert error.value.code == "finance.invalid_task_template_title"


def test_accepts_description_at_task_description_limit(make_task_template: MakeTemplate) -> None:
    template = make_task_template(description="a" * TASK_DESCRIPTION_MAX_LENGTH)

    assert len(template.description) == TASK_DESCRIPTION_MAX_LENGTH


def test_rejects_too_long_description(make_task_template: MakeTemplate) -> None:
    with pytest.raises(InvalidTaskTemplateDescriptionError) as error:
        make_task_template(description="a" * (TASK_DESCRIPTION_MAX_LENGTH + 1))

    assert error.value.code == "finance.invalid_task_template_description"


def test_accepts_the_longest_due_days() -> None:
    assert DueDays(DUE_DAYS_MAX).value == DUE_DAYS_MAX


@pytest.mark.parametrize("days", [-1, DUE_DAYS_MAX + 1, 3_000_000_000])
def test_rejects_due_days_out_of_range(days: int) -> None:
    with pytest.raises(InvalidDueDaysError):
        DueDays(days)
