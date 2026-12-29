from collections.abc import Callable

import pytest

from app.task.core.domain.constants import TASK_DESCRIPTION_MAX_LENGTH
from app.task.core.domain.entities.task import Task
from app.task.core.domain.exceptions import InvalidTaskDescriptionError


def test_accepts_the_longest_description(make_task: Callable[..., Task]) -> None:
    description = "a" * TASK_DESCRIPTION_MAX_LENGTH
    assert make_task(description=description).description == description


def test_rejects_a_too_long_description(make_task: Callable[..., Task]) -> None:
    with pytest.raises(InvalidTaskDescriptionError):
        make_task(description="a" * (TASK_DESCRIPTION_MAX_LENGTH + 1))
