from typing import Protocol

from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.task_details import TaskDetails
from app.task.core.ports.api.queries.get_task_details_query import GetTaskDetailsQuery


class GetTaskDetailsPort(Protocol):
    def execute(self, actor: Actor, query: GetTaskDetailsQuery) -> TaskDetails: ...
