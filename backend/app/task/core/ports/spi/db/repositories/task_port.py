from datetime import date
from typing import Protocol

from app.shared.core.domain.entity_list_page import EntityListPage
from app.task.core.domain.entities.task import Task


class TaskPort(Protocol):
    def exists_in_organization(self, task_id: int, organization_id: int) -> bool: ...

    def get_by_id(self, task_id: int) -> Task | None: ...

    def get_descendants(self, task_id: int) -> tuple[Task, ...]:
        """Subtasks of every level, without the task itself."""

    def create_obj(self, task: Task) -> Task:
        """
        The category is taken from the status, if there is one. Raises InvalidTaskStatusError when
        the status has been deleted or archived in the meantime.
        """

    def update_obj(self, task: Task, fields: frozenset[str]) -> Task:
        """
        Save only the given fields, so an older copy of the task cannot overwrite the other ones.
        A changed status always changes the category too.

        Changes made in parallel cannot create a cycle of parents, a due date before the start date or
        a task with a deleted or archived status: such a save raises InvalidParentTaskError,
        InvalidTaskDatesError or InvalidTaskStatusError.
        """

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
