from typing import Protocol

from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.task_list import TaskListPage
from app.task.core.ports.api.queries.list_organization_tasks_query import (
    ListOrganizationTasksQuery,
)


class ListOrganizationTasksPort(Protocol):
    def execute(self, actor: Actor, query: ListOrganizationTasksQuery) -> TaskListPage: ...
