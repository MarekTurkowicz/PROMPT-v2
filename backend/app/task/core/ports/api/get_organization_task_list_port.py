from typing import Protocol

from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.entities.task import Task
from app.task.core.ports.api.queries.get_organization_task_list_query import (
    GetOrganizationTaskListQuery,
)


class GetOrganizationTaskListPort(Protocol):
    def execute(self, actor: Actor, query: GetOrganizationTaskListQuery) -> EntityListPage[Task]: ...
