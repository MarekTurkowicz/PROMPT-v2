from typing import Protocol

from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.ports.api.queries.get_task_template_list_query import GetTaskTemplateListQuery
from app.shared.core.ports.api.actor import Actor


class GetTaskTemplateListPort(Protocol):
    def execute(self, actor: Actor, query: GetTaskTemplateListQuery) -> tuple[TaskTemplate, ...]: ...
