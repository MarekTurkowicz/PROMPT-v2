from datetime import date
from typing import Protocol

from app.task.core.domain.entities.task import Task
from app.shared.core.domain.entity_list_page import EntityListPage


class TaskPort(Protocol):
    def get_task_page_for_organization(
        self,
        organization_id: int,
        today: date,
        project_id: int | None,
        only_overdue: bool,
        limit: int,
        offset: int,
    ) -> EntityListPage[Task]: ...
