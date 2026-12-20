from typing import Protocol

from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.task_list import TaskListPage
from app.task.core.ports.api.queries.get_organization_task_list_query import (
    GetOrganizationTaskListQuery,
)


class GetOrganizationTaskListPort(Protocol):
    def execute(self, actor: Actor, query: GetOrganizationTaskListQuery) -> TaskListPage: ...
