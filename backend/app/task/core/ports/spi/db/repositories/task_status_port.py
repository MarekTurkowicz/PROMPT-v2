from typing import Protocol

from app.task.core.domain.entities.task_status import TaskStatus


class TaskStatusPort(Protocol):
    """Statuses shared by the whole organization, without the ones of a single project."""

    def get_all_for_organization(self, organization_id: int) -> list[TaskStatus]:
        """Active and archived ones, in their order."""

    def get_task_counts(self, organization_id: int) -> dict[int, int]:
        """Status id -> number of its tasks; statuses without tasks are left out."""

    def create_obj(self, status: TaskStatus) -> TaskStatus:
        """A new default status takes the place of the previous one."""

    def update_obj(self, status: TaskStatus, fields: tuple[str, ...]) -> TaskStatus:
        """
        Save only the given fields and return the saved status. A new default status takes the place
        of the previous one. The default status is never archived, also when it became the default or
        was archived in the meantime.
        """

    def set_order(self, status_ids: tuple[int, ...]) -> None: ...

    def delete_and_clear_tasks(self, status_id: int) -> int:
        """
        Delete the status and return the number of its tasks. They stay in its category without
        a status and remember its name.
        """

    def delete_if_unused(self, status_id: int) -> bool:
        """Return False and change nothing when a task has the status."""
