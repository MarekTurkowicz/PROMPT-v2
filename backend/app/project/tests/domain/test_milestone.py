import pytest

from app.project.core.domain.constants import MILESTONE_NAME_MAX_LENGTH, MILESTONE_POSITION_MAX
from app.project.core.domain.entities.milestone import Milestone
from app.project.core.domain.entities.milestone_progress import MilestoneProgress
from app.project.core.domain.enums.milestone_status import MilestoneStatus
from app.project.core.domain.exceptions import InvalidMilestoneNameError
from app.shared.core.domain.exceptions import InvalidPositionError


def test_strips_name_and_has_defaults() -> None:
    milestone = Milestone(id=None, project_id=1, name="  Design  ")
    assert milestone.name == "Design"
    assert milestone.status is MilestoneStatus.PLANNED
    assert milestone.position == 0
    assert milestone.due_date is None


def test_accepts_name_of_maximal_length() -> None:
    name = "a" * MILESTONE_NAME_MAX_LENGTH
    assert Milestone(id=None, project_id=1, name=name).name == name


@pytest.mark.parametrize("name", ["", "   ", "a" * (MILESTONE_NAME_MAX_LENGTH + 1)])
def test_rejects_invalid_name(name: str) -> None:
    with pytest.raises(InvalidMilestoneNameError):
        Milestone(id=None, project_id=1, name=name)


@pytest.mark.parametrize("position", [-1, MILESTONE_POSITION_MAX + 1])
def test_rejects_position_outside_range(position: int) -> None:
    with pytest.raises(InvalidPositionError):
        Milestone(id=None, project_id=1, name="Design", position=position)


@pytest.mark.parametrize(("done", "total", "percent"), [(0, 0, 0), (1, 3, 33), (199, 200, 99), (4, 4, 100)])
def test_progress_percent(done: int, total: int, percent: int) -> None:
    milestone = Milestone(id=1, project_id=1, name="Design")
    assert MilestoneProgress(milestone, done_tasks=done, total_tasks=total).percent == percent
