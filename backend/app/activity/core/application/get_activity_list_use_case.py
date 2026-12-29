from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.ports.api.get_activity_list_port import GetActivityListPort
from app.activity.core.ports.api.queries.get_activity_list_query import GetActivityListQuery
from app.activity.core.ports.spi.db.repositories.activity_log_port import ActivityLogPort
from app.shared.core.application.read_only import read_only
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetActivityListUseCase(GetActivityListPort):
    def __init__(self, repository: ActivityLogPort, authorizer: Authorizer) -> None:
        self._repository = repository
        self._authorizer = authorizer

    @read_only
    @requires_permission(PermissionEnum.GET_ACTIVITY_LIST)
    def execute(self, actor: Actor, query: GetActivityListQuery) -> EntityListPage[ActivityLog]:
        return self._repository.get_list(query)
