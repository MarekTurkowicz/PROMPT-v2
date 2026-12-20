from datetime import date

import pytest

from app.project.core.domain.constants import PROJECT_NAME_MAX_LENGTH
from app.project.core.domain.entities.project import Project
from app.project.core.domain.enums.project_status import ProjectStatus
from app.project.core.domain.exceptions import InvalidProjectDatesError, InvalidProjectNameError


def test_strips_name_and_keeps_valid_dates() -> None:
    project = Project(
        id=1,
        organization_id=2,
        owner_id=3,
        name="  Alpha  ",
        status=ProjectStatus.ACTIVE,
        start_date=date(2026, 1, 1),
        end_date=date(2026, 1, 1),
    )
    assert project.name == "Alpha"
    assert project.start_date == date(2026, 1, 1)
    assert project.end_date == date(2026, 1, 1)


@pytest.mark.parametrize("name", ["", "   ", "a" * (PROJECT_NAME_MAX_LENGTH + 1)])
def test_rejects_invalid_name(name: str) -> None:
    with pytest.raises(InvalidProjectNameError) as error:
        Project(
            id=None,
            organization_id=1,
            owner_id=1,
            name=name,
            status=ProjectStatus.PLANNED,
        )
    assert error.value.code == "project.invalid_name"


def test_accepts_name_at_max_length() -> None:
    project = Project(
        id=None,
        organization_id=1,
        owner_id=1,
        name="a" * PROJECT_NAME_MAX_LENGTH,
        status=ProjectStatus.PLANNED,
    )
    assert project.name == "a" * PROJECT_NAME_MAX_LENGTH


def test_rejects_end_date_before_start_date() -> None:
    with pytest.raises(InvalidProjectDatesError) as error:
        Project(
            id=None,
            organization_id=1,
            owner_id=1,
            name="Alpha",
            status=ProjectStatus.PLANNED,
            start_date=date(2026, 2, 1),
            end_date=date(2026, 1, 1),
        )
    assert error.value.code == "project.invalid_dates"
