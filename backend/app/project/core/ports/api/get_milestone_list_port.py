from typing import Protocol

from app.project.core.domain.entities.milestone_progress import MilestoneProgress
from app.project.core.ports.api.queries.get_milestone_list_query import GetMilestoneListQuery
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetMilestoneListPort(Protocol):
    def execute(self, actor: Actor, query: GetMilestoneListQuery) -> EntityListPage[MilestoneProgress]: ...
