from collections.abc import Callable
from datetime import date

import pytest

from app.models import Organization, Task, TaskStatus
from app.project.core.domain.enums.status_category import StatusCategory
from app.task.adapter.outbound.relational_db.repositories.task_repository import TaskRepository

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    ("only_without_status", "titles"),
    [(False, ["waiting early", "waiting", "early", "late", "undated"]), (True, ["waiting early", "waiting"])],
)
def test_tasks_without_a_status_come_first(
    organization: Organization,
    create_status: Callable[..., TaskStatus],
    create_task: Callable[..., Task],
    only_without_status: bool,
    titles: list[str],
) -> None:
    todo = create_status("Todo")
    create_task("undated", todo)
    create_task("late", todo, due_date=date(2026, 5, 1))
    create_task("early", todo, due_date=date(2026, 1, 1))
    create_task("waiting", None)
    create_task("waiting early", None, due_date=date(2026, 9, 1))

    page = TaskRepository().get_task_page_for_organization(
        organization_id=organization.pk,
        today=date(2026, 3, 1),
        project_id=None,
        only_overdue=False,
        only_without_status=only_without_status,
        limit=10,
        offset=0,
    )

    assert [task.title for task in page.items] == titles
    assert page.total == len(titles)
    assert (page.items[0].status_id, page.items[0].status_category) == (None, StatusCategory.TODO)
