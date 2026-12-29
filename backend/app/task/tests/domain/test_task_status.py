from collections.abc import Callable

import pytest

from app.project.core.domain.enums.status_category import StatusCategory
from app.task.core.domain.constants import TASK_STATUS_NAME_MAX_LENGTH
from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.domain.exceptions import InvalidDefaultTaskStatusError, InvalidTaskStatusNameError


def test_name_is_trimmed(make_status: Callable[..., TaskStatus]) -> None:
    assert make_status(name="  Review ").name == "Review"


@pytest.mark.parametrize("name", ["", "  ", "a" * (TASK_STATUS_NAME_MAX_LENGTH + 1)])
def test_rejects_invalid_name(make_status: Callable[..., TaskStatus], name: str) -> None:
    with pytest.raises(InvalidTaskStatusNameError):
        make_status(name=name)


def test_default_status_is_active(make_status: Callable[..., TaskStatus]) -> None:
    with pytest.raises(InvalidDefaultTaskStatusError):
        make_status(is_default=True, is_active=False)


@pytest.mark.parametrize(
    "category", [StatusCategory.IN_PROGRESS, StatusCategory.DONE, StatusCategory.CANCELLED]
)
def test_default_status_is_a_todo_one(
    make_status: Callable[..., TaskStatus], category: StatusCategory
) -> None:
    with pytest.raises(InvalidDefaultTaskStatusError):
        make_status(is_default=True, category=category)


@pytest.mark.parametrize(
    ("category", "is_closed"),
    [
        (StatusCategory.TODO, False),
        (StatusCategory.IN_PROGRESS, False),
        (StatusCategory.DONE, True),
        (StatusCategory.CANCELLED, True),
    ],
)
def test_done_and_cancelled_are_closed(category: StatusCategory, is_closed: bool) -> None:
    assert category.is_closed is is_closed
