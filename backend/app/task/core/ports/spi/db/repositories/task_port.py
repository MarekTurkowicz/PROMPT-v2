from datetime import date
from typing import Protocol

from app.shared.core.domain.entity_list_page import EntityListPage
from app.task.core.domain.entities.task import Task


class TaskPort(Protocol):
    def exists_in_organization(self, task_id: int, organization_id: int) -> bool: ...

    def get_task_page_for_organization(
        self,
        organization_id: int,
        today: date,
        project_id: int | None,
        only_overdue: bool,
        only_without_status: bool,
        limit: int,
        offset: int,
    ) -> EntityListPage[Task]: ...
