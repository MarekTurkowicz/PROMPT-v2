from typing import Protocol

from app.activity.core.domain.activity_log_list import ActivityLogListPage
from app.activity.core.ports.api.queries.get_activity_list_query import GetActivityListQuery
from app.shared.core.ports.api.actor import Actor


class GetActivityListPort(Protocol):
    def execute(self, actor: Actor, query: GetActivityListQuery) -> ActivityLogListPage: ...
