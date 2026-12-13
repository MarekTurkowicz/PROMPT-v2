from datetime import date
from typing import Protocol

from app.task.core.domain.task_list import TaskListPage


class TaskPort(Protocol):
    def get_task_page_for_organization(
        self,
        organization_id: int,
        today: date,
        project_id: int | None,
        only_overdue: bool,
        limit: int,
        offset: int,
    ) -> TaskListPage: ...
