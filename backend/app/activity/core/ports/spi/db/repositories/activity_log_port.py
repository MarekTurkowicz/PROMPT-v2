from datetime import datetime
from typing import Protocol

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.ports.api.queries.get_activity_list_query import GetActivityListQuery
from app.shared.core.domain.entity_list_page import EntityListPage


class ActivityLogPort(Protocol):
    def create_log_entry(self, entry: ActivityLog) -> ActivityLog: ...
    def get_list(self, query: GetActivityListQuery) -> EntityListPage[ActivityLog]: ...
    def delete_older_than(self, organization_id: int, cutoff: datetime) -> int: ...
