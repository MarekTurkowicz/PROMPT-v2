from typing import Protocol

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.shared.core.domain.entity_list_page import EntityListPage
from app.activity.core.ports.api.queries.get_activity_list_query import GetActivityListQuery
from app.shared.core.ports.api.actor import Actor


class GetActivityListPort(Protocol):
    def execute(self, actor: Actor, query: GetActivityListQuery) -> EntityListPage[ActivityLog]: ...
