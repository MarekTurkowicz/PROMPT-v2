from typing import Protocol

from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.task_status_results import TaskStatusListItem
from app.task.core.ports.api.queries.get_task_status_list_query import GetTaskStatusListQuery


class GetTaskStatusListPort(Protocol):
    def execute(self, actor: Actor, query: GetTaskStatusListQuery) -> list[TaskStatusListItem]: ...
